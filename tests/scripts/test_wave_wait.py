"""How a wave is waited for (Feature 503): ``tachi-stage.py watch``, by the rules of
``specs/503-wave-deadline/contracts/wave-wait.md`` section 6, rules 1 to 10. Rule 11, the text pins, is the contract-text modules'.

Three kinds of wave are waited for: Phase 2's dispatches, the re-assessment pass's routes and the pass's retry. The cases run in process with the
script's clock and its sleep replaced, so none of them sleeps. Rule 8 alone starts real processes, on a scratch copy of the scripts with lowered
constants. The module also runs in the macOS job, so it uses nothing that only Linux has and holds no tight timing.

Standard library and pytest only, and Python 3.9 syntax.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import types
from pathlib import Path

import pytest

from ..conftest import _load_hyphenated_script

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATE = "2026-12-31"
KINDS = ("dispatch", "reassess", "retry")
NAMES = {"dispatch": ["dsp-001", "dsp-002", "dsp-003"], "reassess": ["spoofing", "tampering", "tool-abuse"],
         "retry": ["spoofing", "tampering", "tool-abuse"]}


@pytest.fixture(scope="module")
def stage():
    return _load_hyphenated_script("tachi_stage_for_the_wave_wait", "tachi-stage.py")


class Clock(object):
    """The script's clock and its sleep: time passes only when the watch sleeps, or when a case moves ``now``."""

    def __init__(self):
        self.start = self.now = 1000.25  # a start keeps its milliseconds
        self.sleeps, self.actions = [], {}

    def read(self):
        return self.now

    def sleep(self, seconds):
        assert seconds >= 0 and len(self.sleeps) < 5000, "the watch is not following its deadline"
        self.sleeps.append(seconds)
        self.now += seconds
        for action in self.actions.pop(len(self.sleeps), ()):
            action()

    def after(self, count, action):
        """Run ``action`` when the ``count``-th sleep from now ends."""
        self.actions.setdefault(len(self.sleeps) + count, []).append(action)

    @property
    def elapsed(self):
        return self.now - self.start


@pytest.fixture
def clock(stage, monkeypatch):
    fake = Clock()
    monkeypatch.setattr(stage, "_system_clock", fake.read, raising=False)
    monkeypatch.setattr(stage, "time", types.SimpleNamespace(sleep=fake.sleep))
    return fake


class Wave(object):
    """One run directory with its run-level plan, and the wait for one kind of wave in it."""

    def __init__(self, stage, root, kind):
        self.stage, self.kind, self.names = stage, kind, list(NAMES[kind])
        self.out = Path(root).resolve() / "run"
        self.out.mkdir()
        self.build = self.out / ".tachi-build"
        self.plan_id = self.new_plan()

    def new_plan(self):
        """A run-level plan, made as Step 1.5 makes it."""
        self.plan_id = self.stage.plan_stage("threat-model", str(self.out), DATE)["plan_id"]
        return self.plan_id

    @property
    def seconds(self):
        return self.stage.WATCH_SECONDS if self.kind == "dispatch" else self.stage.WATCH_SECONDS_REASSESS

    def call(self, names=None, **kwargs):
        names = self.names if names is None else names
        if self.kind == "dispatch":
            return self.stage.watch(str(self.out), names, **kwargs)
        return self.stage.watch_reassess(str(self.out), names, self.kind == "retry", **kwargs)

    def until_over(self, names=None):
        """Call the watch again for as long as it says ``waiting``: the last answer."""
        for _ in range(200):
            code, printed = self.call(names)
            if printed["status"] != "waiting":
                return code, printed
        raise AssertionError("the wave is never over")

    def argv(self, names=None):
        flags = [] if self.kind == "dispatch" else ["--pass", "reassess"] + (["--retry"] if self.kind == "retry" else [])
        return ["watch"] + flags + ["--out", str(self.out)] + list(self.names if names is None else names)

    def land(self, *names):
        """The record or the return file of each name, as the orchestrator leaves it. The watch never reads it."""
        for name in names:
            if self.kind == "dispatch":
                path = self.build / "records" / (name + ".json")
            else:
                path = self.build / "reassess" / "returns" / (name + (".retry" if self.kind == "retry" else "") + ".json")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"{}\n")

    def start_name(self, name):
        return name if self.kind == "dispatch" else "reassess-" + name + (".retry" if self.kind == "retry" else "")

    @property
    def waves(self):
        return self.build / "threat-model" / self.plan_id / "waves"

    def start_path(self, name):
        return self.waves / (self.start_name(name) + ".json")

    def started(self, name):
        return json.loads(self.start_path(name).read_text(encoding="utf-8"))["started_ms"]

    def document(self, name, **changes):
        return dict({"schema": "tachi.wave-start/1", "name": self.start_name(name), "started_ms": 1000250}, **changes)


@pytest.fixture(params=KINDS)
def wave(request, stage, tmp_path):
    return Wave(stage, tmp_path, request.param)


def waiting(names):
    return 0, {"status": "waiting", "pending": list(names)}


def timed_out(names):
    return 3, {"status": "timed-out", "pending": list(names)}


DONE = (0, {"status": "done", "pending": []})


def tree(root):
    """Every path under ``root``: a file or a link with its bytes or target and its modification time, a directory by its name alone."""
    found = {}
    for path in sorted(Path(root).rglob("*")):
        key = path.relative_to(root).as_posix()
        if path.is_symlink():
            found[key] = ("link", os.readlink(str(path)))
        elif path.is_dir():
            found[key] = ("directory",)
        else:
            found[key] = ("file", path.read_bytes(), path.stat().st_mtime_ns)
    return found


def refused(stage, call, *said):
    with pytest.raises(stage.StageError) as stop:
        call()
    assert stop.value.code == 2
    text = stop.value.text()
    assert text.startswith("TACHI THREAT-MODEL FAILED: ") and "Remedy: " in text
    for words in said:
        assert words in text, text


# ---- rule 1: a slice ends in time, with waiting and exit 0

def test_the_constants_of_the_wait(stage):
    assert (stage.WATCH_SLICE_SECONDS, stage.WATCH_POLL_SECONDS) == (50, 5)
    assert (stage.WATCH_SECONDS, stage.WATCH_SECONDS_REASSESS) == (5400, 1800)


def test_a_slice_ends_with_waiting_and_writes_each_pending_names_start(wave, clock):
    assert wave.call() == waiting(wave.names)
    assert clock.sleeps == [5] * 10 and clock.elapsed == 50
    for name in wave.names:
        assert json.loads(wave.start_path(name).read_text(encoding="utf-8")) == wave.document(name)


def test_a_slice_cuts_its_last_sleep(wave, clock):
    assert wave.call(slice_seconds=12) == waiting(wave.names)
    assert clock.sleeps == [5, 5, 2]


def test_pending_keeps_the_argument_order_and_drops_what_has_its_file(wave, clock):
    wave.land(wave.names[1])
    assert wave.call(wave.names[::-1]) == waiting([wave.names[2], wave.names[0]])
    assert not wave.start_path(wave.names[1]).exists()


def test_the_command_line_answers_waiting_at_exit_0(wave, clock, capsys):
    assert wave.stage.main(wave.argv()) == 0
    printed = capsys.readouterr()
    assert json.loads(printed.out) == {"status": "waiting", "pending": wave.names} and printed.err == ""
    assert clock.elapsed == 50


def test_the_slice_is_not_a_command_line_or_environment_setting(wave, clock, capsys, monkeypatch):
    with pytest.raises(SystemExit) as stopped:
        wave.stage.main(wave.argv() + ["--slice-seconds", "1"])
    assert stopped.value.code == 2 and clock.sleeps == []
    for variable in ("WATCH_SLICE_SECONDS", "TACHI_WATCH_SLICE_SECONDS"):
        monkeypatch.setenv(variable, "1")
    assert wave.stage.main(wave.argv()) == 0 and clock.elapsed == 50


# ---- rule 2: the deadline holds across slices

def test_the_deadline_holds_across_slices_and_no_start_is_rewritten(wave, clock):
    assert wave.call() == waiting(wave.names)
    first = tree(wave.waves)
    assert wave.until_over() == timed_out(wave.names)
    assert clock.elapsed == wave.seconds and tree(wave.waves) == first


def test_the_command_line_exits_3_at_the_deadline(wave, clock, capsys):
    wave.call()
    clock.now = clock.start + wave.seconds
    assert wave.stage.main(wave.argv()) == 3
    assert json.loads(capsys.readouterr().out) == {"status": "timed-out", "pending": wave.names}


def test_a_further_slice_a_repeated_call_and_fewer_names_do_not_move_the_deadline(wave, clock):
    wave.call()
    clock.now += 100
    wave.call()
    wave.call(wave.names[1:])
    clock.now = clock.start + wave.seconds - 10
    assert wave.call(wave.names[-1:]) == timed_out(wave.names[-1:])
    assert clock.elapsed == wave.seconds


def test_an_earlier_name_that_has_its_file_does_not_pull_the_deadline_forward(wave, clock):
    earlier, later = wave.names[:2]
    wave.call([earlier])
    wave.land(earlier)
    clock.now = clock.start + 1000
    assert wave.call([earlier, later]) == waiting([later])
    assert wave.until_over([earlier, later]) == timed_out([later])
    assert clock.elapsed == 1000 + wave.seconds


def test_the_deadline_is_the_earliest_start_among_the_names_still_pending(wave, clock):
    """The earlier name lands during a slice, so the deadline is the later name's from then on."""
    earlier, later = wave.names[:2]
    wave.call([earlier])
    wave.call([earlier, later])
    assert wave.started(later) == wave.started(earlier) + 50000
    clock.now = clock.start + wave.seconds - 10
    clock.after(1, lambda: wave.land(earlier))
    assert wave.call([earlier, later], slice_seconds=1000) == timed_out([later])
    assert clock.elapsed == 50 + wave.seconds


def test_a_name_added_later_does_not_move_the_deadline(wave, clock):
    earlier, later = wave.names[:2]
    wave.call([earlier])
    clock.now = clock.start + 1000
    assert wave.until_over([earlier, later]) == timed_out([earlier, later])
    assert clock.elapsed == wave.seconds


# ---- rule 3: a retry wave, and the pass's retry, get their own deadline

def test_a_retry_wave_gets_its_own_deadline(stage, clock, tmp_path):
    wave = Wave(stage, tmp_path, "dispatch")
    assert wave.until_over() == timed_out(wave.names)
    began = clock.now
    assert wave.call(["dsp-004"]) == waiting(["dsp-004"])
    assert wave.until_over(["dsp-004"]) == timed_out(["dsp-004"])
    assert clock.now - began == wave.seconds


def test_the_passs_retry_gets_its_own_start_and_deadline(stage, clock, tmp_path):
    wave = Wave(stage, tmp_path, "reassess")
    assert wave.until_over() == timed_out(wave.names)
    first, began = tree(wave.waves), clock.now
    wave.kind = "retry"
    assert wave.call() == waiting(wave.names)
    assert [wave.started(name) for name in wave.names] == [int(began * 1000)] * 3
    assert wave.until_over() == timed_out(wave.names) and clock.now - began == wave.seconds
    assert {key: value for key, value in tree(wave.waves).items() if key in first} == first
    assert sorted(path.name for path in wave.waves.iterdir()) == sorted(
        "reassess-%s%s.json" % (name, suffix) for name in wave.names for suffix in ("", ".retry"))


# ---- rule 4: a new plan never sees an earlier plan's starts

def test_a_new_plan_never_sees_an_earlier_plans_starts(wave, clock):
    wave.call()
    old, earlier = wave.waves, tree(wave.waves)
    clock.now += 2 * wave.seconds
    wave.new_plan()
    assert wave.waves != old
    began = clock.now
    assert wave.call() == waiting(wave.names)
    assert [wave.started(name) for name in wave.names] == [int(began * 1000)] * 3
    assert tree(old) == earlier


# ---- rule 5: a file that lands in the last sleep counts

def test_a_file_that_lands_in_the_slices_last_sleep_counts(wave, clock):
    clock.after(10, lambda: wave.land(*wave.names))
    assert wave.call() == DONE
    assert len(clock.sleeps) == 10


def test_a_file_that_lands_in_the_last_sleep_before_the_deadline_beats_it(wave, clock):
    wave.call()
    clock.now = clock.start + wave.seconds - 12
    clock.after(3, lambda: wave.land(*wave.names))
    assert wave.call() == DONE
    assert clock.elapsed == wave.seconds


def test_the_deadline_wins_when_it_and_the_slice_end_together(wave, clock):
    wave.call()
    clock.now = clock.start + wave.seconds - 50
    assert wave.call() == timed_out(wave.names)


# ---- rule 6: a start that can't be accepted, no plan, and a start that can't be written

def _text(value):
    return lambda wave, path: path.write_text(value, encoding="utf-8")


def _changed(drop=(), **changes):
    def plant(wave, path):
        document = wave.document(wave.names[0], **changes)
        path.write_text(json.dumps({key: value for key, value in document.items() if key not in drop}), encoding="utf-8")

    return plant


def _elsewhere(wave, path):
    real = wave.out.parent / "elsewhere.json"
    real.write_text(json.dumps(wave.document(wave.names[0])), encoding="utf-8")
    return real


DAMAGED = {
    "empty": _text(""),
    "not json": _text("{"),
    "not an object": _text("[1]"),
    "an extra key": _changed(extra=1),
    "a missing key": _changed(drop=("started_ms",)),
    "another schema": _changed(schema="tachi.wave-start/2"),
    "misnamed": lambda wave, path: path.write_text(json.dumps(wave.document(wave.names[1])), encoding="utf-8"),
    "a start that is text": _changed(started_ms="1000000"),
    "a start that is a fraction": _changed(started_ms=1.5),
    "a negative start": _changed(started_ms=-1),
    "a true start": _changed(started_ms=True),
    "over the cap": lambda wave, path: path.write_text(json.dumps(wave.document(wave.names[0])) + " " * 4096, encoding="utf-8"),
    "a link to a good start": lambda wave, path: os.symlink(str(_elsewhere(wave, path)), str(path)),
    "a dangling link": lambda wave, path: os.symlink(str(wave.out.parent / "nowhere.json"), str(path)),
    "a directory": lambda wave, path: path.mkdir(),
}


@pytest.mark.parametrize("fault", sorted(DAMAGED))
def test_a_damaged_linked_or_misnamed_start_is_exit_2_and_stays_as_it_was(wave, clock, fault):
    path = wave.start_path(wave.names[0])
    path.parent.mkdir()
    DAMAGED[fault](wave, path)
    before = tree(wave.waves)
    refused(wave.stage, wave.call, str(path))
    assert {key: value for key, value in tree(wave.waves).items() if key == path.name} == before
    assert clock.sleeps == []


def test_a_linked_waves_directory_is_exit_2(wave, clock):
    wave.call()
    moved = wave.out.parent / "moved"
    wave.waves.rename(moved)
    os.symlink(str(moved), str(wave.waves))
    before = tree(moved)
    refused(wave.stage, wave.call, str(wave.start_path(wave.names[0])))
    assert tree(moved) == before


@pytest.mark.parametrize("place", ["a-file", "a-link-to-an-empty-directory"])
def test_waves_is_made_through_no_link_and_over_no_file(wave, clock, place):
    target = wave.out.parent / "target"
    target.mkdir()
    if place == "a-file":
        wave.waves.write_bytes(b"")
    else:
        os.symlink(str(target), str(wave.waves))
    refused(wave.stage, wave.call, str(wave.waves))
    assert list(target.iterdir()) == [] and clock.sleeps == []


@pytest.mark.parametrize("fault", ["no-pointer", "a-damaged-pointer", "no-plan-directory", "a-linked-plan-directory"])
@pytest.mark.parametrize("recorded", [False, True], ids=["pending", "every-file-there"])
def test_no_run_level_plan_is_exit_2_and_nothing_is_written(wave, clock, fault, recorded):
    pointer, directory = wave.build / "threat-model" / "current.json", wave.waves.parent
    if recorded:
        wave.land(*wave.names)
    if fault == "no-pointer":
        pointer.unlink()
    elif fault == "a-damaged-pointer":
        pointer.write_text("{}", encoding="utf-8")
    else:
        moved = wave.out.parent / "moved"
        directory.rename(moved)
        if fault == "a-linked-plan-directory":
            os.symlink(str(moved), str(directory))
    before = tree(wave.out.parent)
    refused(wave.stage, wave.call, "plan")
    assert tree(wave.out.parent) == before and clock.sleeps == []


def test_a_start_that_cannot_be_written_is_exit_2_with_the_reason(wave, clock, monkeypatch):
    def full(*args, **kwargs):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(wave.stage.tp, "atomic_write", full)
    refused(wave.stage, wave.call, str(wave.start_path(wave.names[0])), "No space left on device")
    assert clock.sleeps == []


def test_a_refused_start_reaches_stderr_alone_from_the_command_line(wave, clock, capsys):
    path = wave.start_path(wave.names[0])
    path.parent.mkdir()
    path.write_text("{", encoding="utf-8")
    assert wave.stage.main(wave.argv()) == 2
    printed = capsys.readouterr()
    assert printed.out == "" and printed.err.startswith("TACHI THREAT-MODEL FAILED: ") and str(path) in printed.err


# ---- rule 7: a start later than now is replaced, and each row of the clock's table is chosen where it should be

@pytest.mark.parametrize("ahead", [1, 10 ** 12])
def test_a_start_later_than_now_is_written_again_and_no_other(wave, clock, ahead):
    wave.call()
    later = int(clock.now * 1000) + ahead
    wave.start_path(wave.names[0]).write_text(json.dumps(wave.document(wave.names[0], started_ms=later)), encoding="utf-8")
    others = [tree(wave.waves)[wave.start_path(name).name] for name in wave.names[1:]]
    began = clock.now
    assert wave.call() == waiting(wave.names)
    assert wave.started(wave.names[0]) == int(began * 1000)
    assert [tree(wave.waves)[wave.start_path(name).name] for name in wave.names[1:]] == others


def test_a_restarted_computers_wave_times_out_a_full_wait_after_the_restart(wave, clock):
    wave.call()
    clock.start = clock.now = 7.0
    assert wave.until_over() == timed_out(wave.names)
    assert clock.elapsed == wave.seconds


RAW = 8  # the constant that stands in for CLOCK_UPTIME_RAW


@pytest.mark.parametrize("platform,version,constant,row", [
    ("darwin", (3, 12, 0), RAW, "uptime"),
    ("darwin", (3, 9, 6), RAW, "uptime"),
    ("darwin", (3, 9, 6), None, "wall"),
    ("darwin", (3, 10, 0), None, "monotonic"),
    ("linux", (3, 9, 6), None, "monotonic"),
    ("linux", (3, 12, 0), None, "monotonic"),
], ids=["macos", "macos-3.9", "old-macos-build-3.9", "old-macos-build-3.10", "linux-3.9", "linux"])
def test_each_row_of_the_clock_table_is_chosen(stage, monkeypatch, platform, version, constant, row):
    replaced = types.SimpleNamespace(time=lambda: 111.0, monotonic=lambda: 222.0, clock_gettime={RAW: 333.0}.__getitem__)
    if constant is not None:
        replaced.CLOCK_UPTIME_RAW = constant
    monkeypatch.setattr(stage, "time", replaced)
    monkeypatch.setattr(stage, "sys", types.SimpleNamespace(platform=platform, version_info=version))
    assert stage._system_clock() == {"wall": 111.0, "monotonic": 222.0, "uptime": 333.0}[row]


# ---- rule 8: two real processes share the clock

INTERPRETERS = [sys.executable] + (["/usr/bin/python3"] if sys.platform == "darwin" and os.path.exists("/usr/bin/python3") else [])
DEADLINE = ("\nWATCH_SECONDS = 5400\n", "\nWATCH_SECONDS = 2\n")  # lowered once the first process has answered, so a stalled machine can't time it out
LOWERED = {"WATCH_POLL_SECONDS = 5": "WATCH_POLL_SECONDS = 0.05",
           "WATCH_SLICE_SECONDS = 50": "WATCH_SLICE_SECONDS = 0.1"}
READ_THE_CLOCK = "import runpy, sys; print(runpy.run_path(sys.argv[1])['_system_clock']())"


def _python(interpreter, *argv):
    env = {key: value for key, value in os.environ.items() if not key.startswith("PYTHON")}
    return subprocess.run([interpreter, "-B"] + [str(arg) for arg in argv], capture_output=True, encoding="utf-8", timeout=60, env=env)


@pytest.mark.parametrize("interpreter", INTERPRETERS, ids=["this-python", "macos-python"][:len(INTERPRETERS)])
def test_two_processes_share_the_clock_and_a_stored_start_times_out_in_the_second(stage, tmp_path, interpreter):
    if interpreter != sys.executable and _python(interpreter, "-c", "import sys; sys.exit(sys.version_info < (3, 9))").returncode:
        pytest.skip("%s is older than Python 3.9" % interpreter)
    scripts = tmp_path / "scripts"
    shutil.copytree(str(PROJECT_ROOT / "scripts"), str(scripts), ignore=shutil.ignore_patterns("__pycache__"))
    script = scripts / "tachi-stage.py"
    source = script.read_text(encoding="utf-8")
    for old, new in LOWERED.items():
        assert source.count("\n%s\n" % old) == 1, old
        source = source.replace("\n%s\n" % old, "\n%s\n" % new)
    script.write_text(source, encoding="utf-8")
    wave = Wave(stage, tmp_path, "dispatch")

    first_reading = _python(interpreter, "-c", READ_THE_CLOCK, script)
    first = _python(interpreter, script, *wave.argv(["dsp-001"]))
    assert first.returncode == 0 and json.loads(first.stdout)["status"] == "waiting", first.stderr
    started = wave.started("dsp-001")
    time.sleep(2.1)
    assert source.count(DEADLINE[0]) == 1
    script.write_text(source.replace(*DEADLINE), encoding="utf-8")
    second_reading = _python(interpreter, "-c", READ_THE_CLOCK, script)
    second = _python(interpreter, script, *wave.argv(["dsp-001"]))

    assert float(second_reading.stdout) > float(first_reading.stdout), first_reading.stderr + second_reading.stderr
    assert second.returncode == 3 and json.loads(second.stdout)["pending"] == ["dsp-001"], second.stdout + second.stderr
    assert wave.started("dsp-001") == started


# ---- rule 9: close accepts waves/<name>.json and reports any other file there

def _hand_offs(stage, wave):
    """The two hand-off files of checks that passed, which ``close`` folds in."""
    checks = wave.waves.parent / "checks"
    checks.mkdir()
    for check in stage.tp.HANDOFF_CHECKS:
        provenance = check == "provenance"
        document = {"schema": stage.tp.HANDOFF_SCHEMA, "check": check, "plan_id": wave.plan_id, "status": "pass",
                    "counts": dict.fromkeys(stage.tp.KEY_SETS["handoff-counts"][0], 0) if provenance else None,
                    "batches": dict.fromkeys(stage.tp.KEY_SETS["stage-batches"][0], 0) if provenance else None,
                    "warnings": [], "error": None}
        (checks / (check + ".json")).write_text(json.dumps(document), encoding="utf-8")


def _close(stage, wave):
    digest = stage.tp.file_digest(str(wave.waves.parent / "plan.json"))
    return stage.close_stage("threat-model", str(wave.out), wave.plan_id, digest)


def test_close_accepts_the_watchs_starts(stage, clock, tmp_path):
    wave = Wave(stage, tmp_path, "dispatch")
    wave.call()
    for kind in ("reassess", "retry"):
        wave.kind, wave.names = kind, list(NAMES[kind])
        wave.call()
    assert len(list(wave.waves.iterdir())) == 9
    wave.kind = "dispatch"
    wave.land(*NAMES["dispatch"])  # no brief goes with it: the check of those is the provenance check's, not close's
    shutil.rmtree(str(wave.build / "records"))
    _hand_offs(stage, wave)
    code, printed = _close(stage, wave)
    assert (code, printed["undeclared_paths"]) == (0, [])


@pytest.mark.parametrize("name", ["extra.json", "dsp-001.json.bak", "dsp-1.json", "dsp-001.retry.json", "reassess-unknown.json",
                                  "spoofing.json", "reassess-spoofing.retry.retry.json", "sub/dsp-001.json"])
def test_close_reports_any_other_file_in_waves(stage, clock, tmp_path, name):
    wave = Wave(stage, tmp_path, "dispatch")
    wave.call()
    other = wave.waves / name
    other.parent.mkdir(exist_ok=True)
    other.write_bytes(b"{}\n")
    _hand_offs(stage, wave)
    code, printed = _close(stage, wave)
    assert (code, printed["undeclared_paths"]) == (5, [other.relative_to(wave.out).as_posix()])


# ---- rule 10: the watch writes the starts and nothing else

def test_the_watch_writes_the_starts_and_nothing_else(wave, clock):
    wave.land(wave.names[0])
    before = tree(wave.out)
    wave.until_over()
    after = tree(wave.out)
    waves = wave.waves.relative_to(wave.out).as_posix()
    assert {key: value for key, value in after.items() if key in before} == before
    assert sorted(set(after) - set(before)) == sorted([waves] + [
        wave.start_path(name).relative_to(wave.out).as_posix() for name in wave.names[1:]])


def test_a_call_whose_names_all_have_their_files_writes_nothing(wave, clock):
    wave.land(*wave.names)
    before = tree(wave.out)
    assert wave.call() == DONE
    assert tree(wave.out) == before and clock.sleeps == []

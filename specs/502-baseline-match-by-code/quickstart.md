# Quickstart: verifying Feature 502

Run nothing in a shared checkout: some suites rewrite tracked images (#365). Use a scratch clone or this feature's own worktree.

## Offline

The affected modules run in `tachi-install-fidelity.yml`, not in `tachi-pytest.yml`. The gate script splits a suite into shards that run side by side:

```bash
python3 ~/.tachi/tools/488/gate.py mods <tree> <new outdir>
```

The runner's Python environments lived in Feature 488's run directory, which is gone. W0 creates new ones for this feature and points the runner at them. Without the runner, start the independent modules in parallel, for example one process each for `test_tachi_stage.py`, `test_threat_model_checks.py`, `test_tachi_parts.py` and `test_contract_text_374.py`.

## See a refusal by hand

In a finished run's copy, change one entry of `.tachi-build/idmap.json` to `=S-1`, then plan again:

```bash
python3 scripts/tachi-stage.py plan --stage threats-md --out <absolute run copy> --date <the manifest's date>; echo $?
```

Expect exit 3, a `refused` object that names the entry, and no new directory under `.tachi-build/threats-md/`.

## Live

R1 to R4 use `~/.tachi/runs/502/run.sh`, which sets the effort for the main session and the agents, and lifts the 10-minute limit on background agents. R1, R3 and R4 run side by side. R2 needs R1's report.

| Run | Setup | Read |
|---|---|---|
| R1 | `examples/agentic-app` with its shipped report as the baseline, without `--skip-report` | SC-1, SC-2a, SC-2b, the note, the definition of NEW in both files |
| R2 | R1's report as the baseline | SC-4 |
| R3 | A throwaway install of the release candidate, in which only the matching text is v4.48.9's: Phase 3a and the ID map in `orchestrator.md`, and the similarity step, the location key and the ID map's four entry forms in the three reference files. The planning step's exit-3 row, the repair table, the reply after a third refusal and the write-once exceptions stay the release candidate's | SC-5 |
| R4 | The same architecture without a baseline | SC-3's valid map |

A run counts only when its `threats.md` was joined and its record is closed.

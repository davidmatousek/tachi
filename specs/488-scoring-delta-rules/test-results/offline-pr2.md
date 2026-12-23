# T072: offline end-to-end for PR 2

**Result: PASS. SC-4(a), SC-4(c), SC-5's code half, SC-6, SC-7 and S-17 meet their targets offline. The full suites pass, with coverage at 98.34%. No HIGH finding; one MEDIUM and two LOW.**

Code under test: `37fa103d` (PR 2's code is `5a39ca8a`; the later commits change a CI file and records only). "main" is v4.48.8, exported into a scratch folder with `git archive`.

## How it was measured

- The shipped entries ran as commands, over synthetic run folders: `tachi-stage.py` (`plan`, `layers`, `reassess-plan`, `reassess-check`, `reconcile`), `join-threats-md.py` and `check-threat-model.py`.
- No model ran. **Every judgment is made up**: each verdict return file, and the orchestrator's section manifest and parts, were written by a script. The numbers show what the code does, not how a real run behaves. `/tachi.threat-model` and `orchestrator.md` weren't run.
- The manifests give no rows for the coverage and risk-level tables, so each check also warns `section6:mismatch`. That comes from the script, not from tachi.

## Full suites

| Suite | Passed | Failed | Skipped | Against W2′ (`gates.md`) and `prestate.md` |
|---|---|---|---|---|
| F-374 list, 3.11 | 12,902 | 0 | 1 | Same totals. The skip is `prestate.md`'s |
| F-374 list, 3.9 | 12,872 | 0 | 1 | Same totals. The skip is `prestate.md`'s |
| Gated list | 878 | 0 | 1 | Unchanged. The skip is `prestate.md`'s |
| The other CI jobs' modules | 476 | 0 | 2 | Same totals. Both skips are the two sample reports with no layer table |

**Coverage** (`coverage-f374.ini`): **98.34%** (11,248 statements, 187 missed), against the 80% gate.

Each suite ran every collected test (12,903, 12,873, 879 and 478). The four ran at once, and no image test timed out.

## SC-4(a): unchanged architecture file (target 0 candidates)

The `arch-change` baseline, with this run's architecture file replaced by the baseline's copy and the inventory rebuilt from the baseline's components.

| Inventory | State | Candidates | Removed | Renames |
|---|---|---|---|---|
| Every description reworded | `unchanged` | **0** | 0 | 0 |
| Reworded, and one type and one zone's label changed too | `unchanged` | **0** | 0 | 0 |

Both runs resolve `AGP-2` with the cause `rule-change`, condition `persistent-state`: the reworded descriptions no longer name an agent memory. That is the known limit for the release notes (an `AGP-` finding can be resolved on an unchanged file).

## SC-4(c): each seeded change (target: candidates for each change that names a component)

The `arch-change` fixture: 18 candidates, **equal to `expected-outcomes.json`** in IDs, `why` and `lines`; none left out. Removed: `Cache Proxy`, `Legacy Exporter`. Rename: `Notice Sender` to `Alert Dispatcher`.

| Seeded change | Candidates |
|---|---|
| Control added | I-1, S-3 |
| Control removed | S-2, T-1 |
| Reworded line | AG-1, LLM-1 |
| Flow added | AG-2, I-4 |
| Flow removed | E-1, I-2, T-5 |
| Type | T-2 |
| Trust level (zone heading) | E-2, I-5, T-3 |
| Rename | D-1, T-6 |
| Removed component | D-3 (its neighbour) |
| Line that names no component; isolated pair | none |

**The unnamed line.** The check warns `arch-change:unnamed-lines` for 8 lines (19, 21, 71, 78, and baseline 19, 21, 71, 72). A second run that only appends one sentence naming no component gives 0 candidates and the warning for that one line.

**Carried through to the check,** with made-up verdicts: S-2 lowered (likelihood HIGH to LOW) and T-1 `no-longer-applies`, all others `unchanged`.

- `reassess-check`: 24 unchanged, 1 updated, 5 resolved (1 verdict, 3 component-removed, 1 `AGP-`).
- `reconcile` and the joiner exit 0. The check exits 5 (warnings), with no error.
- Section 4c holds the five resolved rows: T-1 with the made-up reason and `Cause: baseline line 79.` plus the note; the three removed-component rows with the fixed text; `AGP-2` with the `architecture-change` text.
- Section 8 counts 0 NEW, 24 UNCHANGED, 1 UPDATED, 5 RESOLVED, 30 in all, and lists `S-2: likelihood HIGH to LOW, risk Critical to Medium.` with its reason.
- Notes: `reassess:lowered` (S-2) and `reassess:resolved` (all five, each with component, old level and reason). Neither is a warning.
- The renamed component's rows show `Alert Dispatcher` and keep the baseline's threat text.

**A failed and a timed-out route** (spoofing, tampering): 7 findings unassessed, `reassess:unassessed` names both routes and lists the IDs by reason, and Section 8 shows `Carried, not re-assessed: 7`.

## SC-5, the code half: byte-identical (target identical)

The same inventory, findings and baseline, run twice under different `PYTHONHASHSEED` values: the `arch-change` pass through the joiner, and a stateless join of `mermaid-agentic-app`'s findings. `threats.md`, `layers.json`, `agp.json`, `plan.json`, `checked.json` and all eight re-assessment inputs are **byte-identical**.

## SC-6: patterns on `mermaid-agentic-app` (target 0 other than `none`)

Each recorded finding set was replayed as a stateless run through `layers` and the joiner, and Section 7's Pattern column was counted.

| Finding set | Findings | Labelled as recorded | Labelled by PR 2 |
|---|---|---|---|
| The shipped `examples/mermaid-agentic-app/threats.md` | 19 | 0 | **0** |
| L0 control, run 1 (v4.48.7) | 70 | 0 | **0** |
| L0 control, run 2 (v4.48.7) | 68 | 22 | **0** |

`layers` plans no `AGP-` finding, and Section 4b isn't written. Run 2's model-authored `AGP-1` wasn't replayed: the joiner refuses a NEW `AGP-` finding that `agp.json` doesn't plan (exit 2), as §7a says.

## SC-7: the calibration message (target: 0 ratings changed)

A baseline written by the joiner, then a run on an unchanged architecture file with NEW and carried findings, through `check-threat-model.py`.

| Set (HIGH/total) | New | Carried | Message |
|---|---|---|---|
| Skewed | 20/40 | 4/40 | yes |
| Balanced | 11/40 | 10/40 | no |
| Small group | 20/29 | 4/40 | no |
| At the 15-point gap | 10/40 | 4/40 | yes |
| Under it | 9/40 | 4/40 | no |

In all five, `threats.md` is byte-identical before and after the check, and every Section 3 likelihood and level is the one written. The message is under `advisories` and on a `NOTE` line.

## S-17: a PR 1-written baseline loads

The baseline was written by v4.48.8's `plan`, `reconcile`, `join-threats-md.py` and `id-mark`: a first run, then a second run over it with E-3 resolved. PR 2 then ran over it on the changed architecture.

- `layers`, `reassess-plan`, `reassess-check`, `reconcile` and the joiner exit 0; the check has no error.
- The candidates are the same 18, none left out.
- Of 29 open findings, 24 stay open and 5 are resolved (T-1, T-4, I-6, D-2, AGP-2). None is lost.
- In Sections 3 and 4, apart from Status and Layer, the only changed cells are S-2's likelihood and level (the made-up verdict) and the renamed component's name on T-6 and D-1.

## The edge case: a code-resolved finding with no usable `last_risk_level`

**Reached, and the run can fail. It needs a baseline value outside the five levels, so it is EE-1 (MEDIUM).**

| Input | What happens |
|---|---|
| `arch-change`, T-4's level in its baseline category row set to `Moderate` | `resolved:component-removed`; `reconcile` asks for the full form. With the level that `baseline-index` prints, as `orchestrator.md` says: the batch exhausts, **exit 4**. With `Medium`: exit 0, and the run completes |
| `Moderate` replaced by `**Medium**` | The parser drops the emphasis; no problem |
| All shipped `examples/**/threats.md` in table form | Only the old `agentic-app` test output (2026-03-25) has unusable rows, 7 of 38 |
| That old output as the baseline, one component removed | AG-3 and AG-4 reach the case. A valid level passes `reconcile`, but the run still fails at the joiner (exit 4) on **UNCHANGED** rows with shifted cells. That read-back predates PR 2 (main's joiner has it too, by reading; not run) |

## Findings

### EE-1 (MEDIUM): the full form of a code-resolved finding can't be written as the instruction says

- **Where:** `.claude/agents/tachi/orchestrator.md:783`; `scripts/tachi_parts.py:1982` (`baseline_item`).
- **What goes wrong:** a baseline row whose level isn't Critical, High, Medium, Low or Note, on a component that this run removes (or an `AGP-` finding that `agp.json` resolves). The reference form is refused. The instruction says to write `last_risk_level` as "the `risk_level` that the projection holds", which is the same bad value, so the batch exhausts and the run fails (exit 4). If the orchestrator writes another level instead, it is accepted unchecked and Section 4c shows it.
- **Confirmed:** by run (table above).
- **Severity:** MEDIUM, not HIGH: it needs an edited or damaged baseline. No shipped input completes a PR 2 run and hits only this.
- **Smallest fix:** in `orchestrator.md`, say that when the projection's `risk_level` isn't one of the five, `last_risk_level` is the level that the baseline's Section 7 shows.
- **Files:** `.claude/agents/tachi/orchestrator.md`; `tests/scripts/test_contract_text_374.py` (line 4635 pins the sentence). No contract change.

### EE-2 (LOW): the resolved note prints `.;` between entries

- **Where:** `scripts/check-threat-model.py:724` (`pass_notes`).
- **What goes wrong:** each reason ends with a full stop and entries are joined with `; `, so the note reads `…in the architecture.; I-6 …`.
- **Confirmed:** by run. Wording only.
- **Smallest fix:** drop the reason's final full stop before the join. **Files:** `scripts/check-threat-model.py`, and its expected text in `tests/scripts/test_threat_model_checks.py`. Read §9 as fixing the parts, not the punctuation; the architect can say otherwise.

### EE-3 (LOW): no committed test carries the `arch-change` pass through the joiner and the check

- **Where:** `tests/scripts/test_reassessment_pass.py` stops at `checked.json` (it leaves the overlay to the joiner's tests, which use synthetic worlds).
- **What goes wrong:** a disagreement between the real planner's outputs and the joiner or check on this fixture would show only in a run like this one, or in L6.
- **Confirmed:** by reading.
- **Smallest fix:** one test that writes the parts by reference after `reassess-check` and runs `reconcile`, the joiner and the check. **Files:** `tests/scripts/test_threats_md_join.py`.

## Observations (no finding; for L5, L6 and the PM)

- **Many `Unclassified` components.** On `arch-change`, `layers` names a layer for 2 of 16 components (`Search Index` L2, `Queue Worker` L4). "Planning Agent" and "Intake API" match no keyword. On `mermaid-agentic-app`, the orchestrator becomes L3 (the shipped file says L1), and `External API`'s layer depends on the run's description of it. This follows §3's word lists.
- **The `architecture-change` reason for `AGP-2`** lists 20 changed lines and offers tool and MCP servers as an example, though its condition is persistent state. Both are §7's fixed text.

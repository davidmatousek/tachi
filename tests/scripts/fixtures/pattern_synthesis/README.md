# Pattern Synthesis Test Fixtures

Fixtures for `tests/scripts/test_pattern_synthesis.py`, which runs the rules of
`scripts/tachi_maestro_rules.py` (Phase 3.6 pattern synthesis) on small
architectures.

## Contents

- `arch_*.yaml` — Phase 1 architecture abstracts: each component's name, DFD type
  and, where it matters, description, and the data flows.
  `arch_mermaid_agentic_app.yaml` holds the tables of the real
  `examples/mermaid-agentic-app/threats.md`. The others are synthetic: one per
  baseline example, the `single_agent_with_fine_tuning` case (architect LOW-5)
  and the `agentic_app_extended` case.

- `threats_pre_f142.md` — pre-Feature-142 threats.md snapshot (Section 7
  findings table WITHOUT the Pattern column). Used to exercise
  backward-compat parsing (FR-017 default `none`).

- `threats_post_f142.md` — post-Feature-142 threats.md snapshot (Section
  7 findings table WITH the Pattern column, including `—` empties and
  canonical pattern enum values).

The rule table isn't copied here: the tests use the module's, and
`test_maestro_rules.py` compares it with the shared reference.

# CAPABILITIES.md — CI-Verified Capability Registry (`academic-writing`)

Every row below maps a first-principles manuscript, rigor, workbench, or code-release capability to an executable script/module, symbol, and automated test verified by `tests/test_packaging.py::test_capabilities_registry_matches_live_code_and_tests`.

| ID | Capability | File | Symbol | Test |
|---|---|---|---|---|
| AW-01 | 23-feature empirical peer `.tex` cohort fingerprinting (LOO-calibrated, SHA-256 deduplicated) | `skills/academic-writing/scripts/aw_lint/tex_fingerprint.py` | `build_peer_tex_fingerprint` | `tests/test_peer_tex_fingerprint.py::test_5_peer_icml_watermark_calibration_and_anti_displacement` |
| AW-02 | L0–L5 monotonic defect ratchet, two-sided envelopes, and oscillation guard | `skills/academic-writing/scripts/aw_lint/ratchet.py` | `verify_and_advance_ratchet` | `tests/test_layered_ratchet_and_craft.py::test_six_layer_monotonic_ratchet_blocks_cross_layer_regression_and_oscillation` |
| AW-03 | Scoped per-theorem quantifier, inequality, constant, and citation preservation | `skills/academic-writing/scripts/aw_lint/evidence.py` | `compare_documents` | `tests/test_evidence_compare.py::test_evidence_mutations_are_detected` |
| AW-04 | Reverse-outline structural diagnostician & deterministic `Old -> New` crosswalk | `skills/academic-writing/scripts/aw_lint/overhaul.py` | `diagnose_manuscript_overhaul` | `tests/test_layered_ratchet_and_craft.py::test_round10_overhaul_diagnose_crosswalk_ratchet_epochs_and_workbench_v2` |
| AW-05 | Related Work anti-laundry-list (`AW815`), filler bullet (`AW816`), and causal overclaim (`AW817`) checks | `skills/academic-writing/scripts/aw_lint/craft_layers.py` | `analyze_layered_craft` | `tests/test_round11_release_rigor_and_craft.py::test_aw815_aw816_aw817_craft_rules` |
| AW-06 | Offline KaTeX HTML diff & R&R workbench (`aw.review/1` & `aw.review/2`) + `latexdiff` | `skills/paper-workbench/scripts/build_review_html.py` | `build_html_string` | `tests/test_round11_release_rigor_and_craft.py::test_workbench_accepts_aw_review_v2_cli` |
| AW-07 | Decimal-exact numerical provenance tracer & `--design` causal-identification checklist | `skills/paper-rigor/scripts/number_trace.py` | `audit_empirical_design` | `tests/test_round11_release_rigor_and_craft.py::test_empirical_design_checklist_did_iv_rdd_rct_observational` |
| AW-08 | Per-library RNG seed audit (`CR104`), 6-hyperparameter drift (`CR108`), synthetic fallback (`CR109`), scratch files (`CR110`), filler comments (`CR111`), and dead badges (`CR205`) | `skills/code-release/scripts/release_audit.py` | `audit_repository` | `tests/test_round11_release_rigor_and_craft.py::test_code_release_per_library_rng_hyperparams_and_ai_toy_tells` |

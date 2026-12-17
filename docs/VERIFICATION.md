# Submission checks (2026-12-15)

- Re-ran frozen evaluator: 218 reviews, 29 schema-invalid responses; macro-F1 0.4897257714 baseline and 0.4893461925 LLM.
- Re-ran product scope from original sample, product counts and matched metadata; scope tables and summary match the archived files byte for byte.
- Generated both evaluation charts.
- Parsed all Python scripts and notebook JSON files.
- Original GPU inference notebooks included unchanged, not re-executed. No full-metadata rematch was re-run.
- Historical evaluation manifest preserves its original model-provenance statement; the subsequently supplied notebooks configure Qwen/Qwen2.5-3B-Instruct. They contain no saved execution outputs.

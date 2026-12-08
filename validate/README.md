# validate

- `validate_eval.py <run_name> <out_json>`: independent validator written from PROTOCOL.md. It imports nothing from src/ or scripts/ and needs the evaluation slice in the shared cache, because it checks the slice hashes.
- `compare_rerun.py <run_a> <run_b> <out_json> <command text>`: compares TPR-gap, accuracy and verdicts of two runs. It reads only results/runs/, so it works offline. The output file must not exist yet.

Both use the Python standard library only.

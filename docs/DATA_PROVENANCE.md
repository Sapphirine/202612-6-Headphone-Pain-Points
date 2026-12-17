# Data provenance

Frozen prediction source: https://drive.google.com/file/d/12gKjvXNkE-MMax5ZxP9XdhGPn9-RgIcv/view

`evaluation/Frozen_Label_Source_224.csv` contains the 224 scoped test candidates and six recorded exclusions. `evaluation/Frozen_Predictions_400.jsonl` is the original prediction snapshot. SHA-256 input hashes are recorded in `evaluation/Evaluation_Manifest.json`.

Labels were initially AI-assisted, then verified as reported by the user. Product title review decisions embedded in the scope script are recorded analyst decisions, not learned inference or sentiment labels. Corpus-level complaint proportions and performance scores have different denominators. The evaluation is a selected sample and does not estimate population product defect rates.

The two original teammate notebooks were retrieved from the shared Drive folder on 2026-12-15, unchanged. Their cells have no saved execution outputs. Large source files are accessed separately through the dataset provider or team Drive.

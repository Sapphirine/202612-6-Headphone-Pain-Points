# Group 202612-6: Product Pain Points from Customer Reviews

**Authors:** Yijing Zhang (yz5049) and Zuer Weng (zw3118), Columbia EECS E6893.

## Download the complete source

The complete source code, original notebooks, review samples, reference labels, frozen predictions, evaluation outputs and figures are in [Headphone_Project_Source.zip](Headphone_Project_Source.zip). The archive preserves all folders and contains no virtual environment or Git history.

Extract the archive and run from its `GitHub_Submission` folder:

```sh
unzip Headphone_Project_Source.zip
cd GitHub_Submission
python3 evaluation/evaluate_final.py
python3 -m pip install -r requirements-evaluation.txt
python3 scripts/plot_results.py
```

The evaluator needs no model download, GPU or API key. Primary macro-F1: baseline **0.490**, LLM **0.489**, on the same **218** test reviews.

The full package documentation follows.

---

# Product Pain Points from Customer Reviews

Columbia E6893 final project — Yijing Zhang (yz5049) and Zuer Weng (zw3118).

Compare keyword rules and LLM extraction for battery, sound, comfort, connectivity, and durability complaints in Amazon headphone-related reviews.

## Quick reproduction (CPU, no model download)

Python 3.10+ is recommended. The evaluator uses only the Python standard library.

```sh
python evaluation/evaluate_final.py
pip install -r requirements-evaluation.txt
python scripts/plot_results.py
```

The first command regenerates the evaluation CSV files and provenance manifest from the included frozen inputs. The second script generates two charts in `results/`. No API key or GPU is needed for this path. Running the evaluator overwrites derived evaluation outputs, not its frozen input files.

## Results

Both methods were compared on the same 218 included test reviews (1,090 binary review-aspect decisions). The primary mapping counts LLM `negative` or `mixed` as a complaint. Malformed entries yield no extracted complaint; affected reviews remain in the denominator.

| Method | Macro-F1 |
|---|---:|
| Keyword baseline | 0.489726 |
| LLM | 0.489346 |

Connectivity F1: baseline 0.186, LLM 0.500. 29 of 218 LLM responses contain schema issues. Strict-negative and common-valid-subset results are sensitivity analyses; see `evaluation/Macro_F1_Summary.csv`. No significance test or measured distributed speedup is claimed.

## Repository structure

- `notebooks/Headphone_PartA.ipynb`: teammate's original Colab workflow, corpus construction, baseline, 400-review LLM inference.
- `notebooks/Headphone_PartA2.ipynb`: teammate's original Spark aggregation and checkpointed batch LLM inference. Run after Part A; adjust its Drive `OUT` path to your copy.
- `scripts/match_metadata.py`: optional streaming match against the full compressed Electronics metadata.
- `scripts/build_scope.py`: reproduce rule-based product scope and recorded metadata-title decisions.
- `scope/`: frozen metadata matches, scope decisions and counts.
- `evaluation/`: final labels, frozen predictions, evaluator, error cases, metrics and provenance.
- `scripts/plot_results.py`: final evaluation figures.
- `docs/`: data and contribution notes.

## Data and original inference

Source: https://amazon-reviews-2023.github.io/ . Original corpus: 27,792 reviews; LLM outputs available for 4,338. The 400-review annotation sample was split by its original row order into 100 development and 300 test reviews; scope filtering retained 224 test candidates and six further content exclusions left 218. Do not combine development records with final testing or tune on the final test.

Full corpus files remain in the team's shared folder: https://drive.google.com/drive/folders/1HL-OXjs3MOGeasqSwA2ul1cmV_AmSRSs . The original `baseline_by_product.csv` and `label_sample_400.csv` are included in `data/`. For scope regeneration, run `python scripts/build_scope.py`. The included metadata subset avoids redownloading full metadata. For full metadata rematching, place `meta_Electronics.jsonl.gz` in `data/` and run `python scripts/match_metadata.py` first.

The original notebooks configure `Qwen/Qwen2.5-3B-Instruct`, greedy generation and at most 220 new tokens, with review input truncated to 1,500 characters. They require Colab/Google Drive and a suitable GPU plus the model dependencies. The original notebook execution outputs are empty; configuration is code evidence, not an independently verified log of every historical prediction. Re-running sampling/inference may not reproduce archived outputs bit for bit; the frozen evaluation inputs reproduce the reported scores.

## Contributions and AI assistance

Zuer Weng supplied corpus construction, keyword extraction, LLM inference, and Spark aggregation notebooks and prediction files. Yijing Zhang handled product-scope review, reference-label verification, comparative evaluation, error analysis and presentation of results. AI assisted code preparation, initial label/evidence drafts, analysis and presentation writing. The user reported checking the labels; no independent expert-only benchmark or double-annotator agreement study was performed. See the included manifest for the recorded verification provenance. Final labels and six exclusions are frozen for evaluation.

This repository does not claim a deployed dashboard, measured inference cost, or a benchmarked Spark speedup. Original data and model usage remain subject to their providers' terms; no new blanket data license is asserted here.

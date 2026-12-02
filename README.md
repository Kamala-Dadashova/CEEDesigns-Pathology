# CEEDesigns-Pathology

**Research prototype · synthetic feasibility study · v0.1.0**

Can a patient-specific sequential experimental design decide whether another breast pathology whole-slide image (WSI) is worth analyzing? This companion project investigates a potential cross-domain application of [CEEDesigns.jl](https://github.com/Merck/CEEDesigns.jl), motivated by [Koyun et al., Cancers 2026](https://doi.org/10.3390/cancers18162540).

**Status:** executed Python mathematical proof of concept; native Julia API demonstration is an unexecuted scaffold. No real patient data, WSI processing, MIL model, clinical validation, external adoption, or Wake Forest endorsement. The prototype was prepared with AI assistance for the repository owner's review. It is not an official Merck or Wake Forest project. The upstream package is a team-developed project; no upstream code is copied here.

## What problem does it solve?

The original pathology paper found patient-level predictions depend on which slides are analyzed, and all-slide aggregation improved performance across six MIL architectures. It did not establish an optimal acquisition policy. This prototype treats each slide analysis as a costly experiment and learns a policy that can stop or select another slide. Unlike a fixed protocol, the policy may use different numbers and orders of slides for different patients.

## Run the reproducible study

Tested with Python 3.13.5. From repository root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_experiment.py
```

The run regenerates all data and numerical/figure outputs. Seeds and operating points are written to `results/configuration.json`. Python package versions are pinned; results may differ slightly across platforms. The synthetic dataset is not derived from clinical records. CI configuration is provided, not yet run on GitHub.

## Main findings (synthetic test, 122 patients / 400 slides)

| Strategy | Mean slides | AUROC | Brier | Sensitivity (0.5 threshold) |
|---|---:|---:|---:|---:|
| Random one slide | 1.000 | 0.699 | 0.1874 | 0.342 |
| Preview-ranked one slide | 1.000 | 0.775 | 0.1627 | 0.500 |
| Random fixed two slides | 2.000 | 0.783 | 0.1656 | 0.421 |
| Preview-ranked two slides | 2.000 | 0.796 | 0.1621 | 0.447 |
| All slides | 3.279 | 0.794 | 0.1625 | 0.500 |
| Permissive lookahead | 1.000 | 0.775 | 0.1627 | 0.500 |
| Confidence stopping, stricter | 2.377 | 0.762 | 0.1649 | 0.500 |
| Greedy, stricter | 1.730 | 0.757 | 0.1635 | 0.447 |
| Multi-step lookahead, stricter | 2.246 | 0.760 | 0.1709 | 0.395 |

The stricter lookahead consumed 274 rather than 400 slide units (31.5% reduction) and stopped early for 83/122 patients. However, Brier and AUROC deteriorated compared with all slides; preview-ranked two-slide inference was better on both resource use and accuracy in this run. The permissive policy collapsed to preview-ranked single-slide inference. **No superiority of multi-step lookahead, non-inferiority, monetary savings, or real clinical impact is established.** This is an engineering demonstration and a negative/inconclusive comparative benchmark, not evidence of external uptake.

![Tuning cost-performance curve](results/tuning_tradeoff.png)

See [technical report](docs/TECHNICAL_REPORT.md), [evaluation protocol](docs/EXTERNAL_EVALUATION_PROTOCOL.md), [data dictionary](data/README.md), [full metrics](results/metrics.csv), [paired intervals](results/paired_bootstrap.csv), and [Julia notes](julia/README.md).

## Repository structure

- `src/pathology.py`: generator, smoothed historical joint model, exact Bellman recursion and baselines.
- `run_experiment.py`: fixed seeds, operating-point selection, held-out evaluation, stress tests, paired intervals and figures.
- `tests/`: seven tests (including label and unrevealed-outcome leakage checks).
- `data/`: generated long-format patient/slide tables.
- `results/`: patient-level traces, metrics, tuning sweep, plots, logs and run configuration.
- `julia/`: native package setup and untested illustrative integration; not the source of Python results.
- `docs/`: technical report and a proposed external evaluation protocol.

## Attribution and release

Conceptual basis: Bíma et al., *Cost-Aware Triage in Drug Discovery: A CEEDesigns.jl Case Study at MSD*, DOI [10.1007/978-3-032-37685-5_49](https://doi.org/10.1007/978-3-032-37685-5_49), and the CEEDesigns.jl software manuscript provided for this work; upstream [MIT-licensed software](https://github.com/Merck/CEEDesigns.jl). Biomedical motivation: Koyun et al., DOI above. No endorsement or authorship by these research teams is implied. The companion code has no explicit redistribution license yet: obtain appropriate institutional/IP approvals, review authorship and AI disclosure, and choose a license before public release. Research only; not for diagnosis or treatment.

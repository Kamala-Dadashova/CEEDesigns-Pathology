# CEEDesigns-Pathology

### Cost-aware sequential information acquisition for biomedical decision-making

**Research prototype | v0.1.1 | Synthetic benchmark**

How much additional evidence is worth acquiring before making a prediction? In resource-constrained biomedical workflows, the answer depends on what is already known, what uncertainty remains, how informative the next measurement could be, and what it costs to obtain it. Fixed acquisition protocols do not explicitly optimize these trade-offs for individual cases.

CEEDesigns-Pathology explores a decision-theoretic approach to this problem in multi-slide breast cancer digital pathology. Inspired by the open-source [CEEDesigns.jl](https://github.com/Merck/CEEDesigns.jl) framework for cost-efficient experimental design, the project formulates slide analysis as a finite-horizon sequential decision problem: **select the next informative observation, update the predictive distribution, or stop when further acquisition is not justified by its expected value.**

> **Research status:** The Python proof of concept has been executed on synthetic data. Native CEEDesigns.jl integration is an unexecuted scaffold. The benchmark demonstrates adaptive acquisition and quantifies its trade-offs; it does not establish clinical validity, superiority over simple baselines, or external adoption.

## 1. The scientific problem

Multi-slide pathology presents a fundamental information-acquisition challenge. Tissue heterogeneity and sampling variability can make different slides from the same patient yield different predictions. Analyzing every available whole-slide image (WSI) may improve predictive reliability, but requires additional feature extraction, inference and computational resources. Conversely, analyzing a single slide may omit useful biological information.

[Koyun et al. (2026)](https://doi.org/10.3390/cancers18162540) documented sampling-induced prediction uncertainty across six multiple-instance learning architectures, motivating the investigation of sequential slide addition. This project addresses the complementary decision problem: not how to train a better image classifier, but how to determine **which available evidence to acquire and when to stop**.

The underlying formulation is domain-independent. Whenever observations are costly, partially observed, statistically dependent and useful for predicting a target, information acquisition can be treated as a sequential optimization problem.

## 2. What the methodology brings

| Strategy | Decision mechanism | Principal limitation |
|---|---|---|
| Exhaustive acquisition | Analyze all available observations | Does not explicitly optimize marginal information value against cost |
| Fixed-size acquisition | Apply the same evidence budget to every case | Cannot respond to individual uncertainty |
| Preview-ranked acquisition | Prioritize inexpensive quality metadata | Quality is not necessarily conditional predictive value |
| Confidence-based stopping | Stop when current predictive confidence is sufficient | Does not directly estimate the value of future observations |
| Greedy information acquisition | Optimize immediate expected risk reduction | May miss complementary information available over several actions |
| Multi-step cost-aware planning | Evaluate future evidence trajectories, costs and stopping decisions jointly | Requires a reliable conditional outcome model; planning incurs overhead |

The potential advantage is not automatic accuracy improvement. It is a principled mechanism for allocating measurement effort, accounting for information redundancy and complementarity, exposing the cost–performance frontier, and deciding when a simpler policy is preferable. These advantages must be verified empirically for each setting.

The prototype separates the acquisition policy from the prediction model. This enables controlled comparisons using a shared historical probability model rather than conflating changes in model architecture with changes in acquisition strategy. The present implementation models acquisition of existing digital slide results, not physical slide collection, tissue sampling or clinical testing.

## 3. Mathematical framework

Let a state $s$ contain the acquired observations and available candidate actions. Let $p(s)=P(Y=1\mid s)$ be the posterior probability of a binary target. With Brier loss, the conditional Bayes risk is $R(s)=p(s)(1-p(s))$.

The acquisition policy minimizes the expected terminal risk plus a penalty for acquisition:

$$
\min_{\pi}\;\mathbb{E}_{\pi}\left[R(s_T)+\lambda\sum_{j\in A_T}c_j\right].
$$

The Bellman recursion compares termination against every available acquisition:

$$
V(s)=\min\left\{R(s),\;\min_{j\notin A_s}\left[\lambda c_j+\sum_z P(Z_j=z\mid s)V(s\cup\{j:z\})\right]\right\}.
$$

The implemented model estimates coherent posterior probabilities and conditional transitions from a smoothed historical joint distribution, preserves dependence between observations, and uses exact dynamic programming for small discrete states. The current benchmark uses unit slide costs; the general formulation allows heterogeneous acquisition costs. Stopping is disallowed before the first observation.

The upstream CEEDesigns.jl framework uses case-guided similarity weighting and Monte Carlo tree search. The Python implementation is a related finite-state formulation, **not a port or benchmark of the native Julia package**. See [mathematical details](docs/TECHNICAL_REPORT.md) and [native integration notes](julia/README.md).

## 4. Benchmark design

| Population | Synthetic patients | Purpose |
|---|---:|---|
| Development | 3,200 | Estimate historical conditional distributions |
| Tuning | 1,200 | Select acquisition penalties and stopping thresholds |
| Primary test | 122 | Evaluate policies on 400 simulated slide observations |

Synthetic generation includes correlated within-patient measurements, slide-quality heterogeneity, discordant sampling and noisy scores. Additional scenarios examine weaker signals, stronger dependence and score distribution shift. No actual clinical images, patient records or trained pathology models are used. The primary test matches only the aggregate sample sizes of the motivating publication. The stricter operating point was added after inspection of the initial experiment and is exploratory, not confirmatory.

## 5. Results: predictive reliability versus resource consumption

The benchmark compares acquisition policies on the same 122 synthetic patients using a shared prediction model. One resource unit denotes one processed slide, excluding preview and planning overhead.

| Policy | Mean slides ↓ | Slides avoided vs all | AUROC ↑ | Brier ↓ | Sensitivity at 0.5 ↑ |
|---|---:|---:|---:|---:|---:|
| Random one slide | 1.000 | 69.5% | 0.699 | 0.1874 | 0.342 |
| Preview-ranked one slide | 1.000 | 69.5% | 0.775 | 0.1627 | 0.500 |
| Random two slides | 2.000 | 39.0% | 0.783 | 0.1656 | 0.421 |
| Preview-ranked two slides | 2.000 | 39.0% | 0.796 | 0.1621 | 0.447 |
| All slides | 3.279 | 0.0% | 0.794 | 0.1625 | 0.500 |
| Permissive lookahead | 1.000 | 69.5% | 0.775 | 0.1627 | 0.500 |
| Confidence stopping (stricter) | 2.377 | 27.5% | 0.762 | 0.1649 | 0.500 |
| Greedy (stricter) | 1.730 | 47.3% | 0.757 | 0.1635 | 0.447 |
| Multi-step lookahead (stricter) | 2.246 | 31.5% | 0.760 | 0.1709 | 0.395 |

**What the benchmark demonstrates.** Under the stricter exploratory operating point, multi-step planning processed 274 rather than 400 slides, avoided 126 acquisitions, and stopped before exhaustive acquisition for 83 of 122 patients (68.0%). It selected between one and five slides according to available evidence. The paired mean acquisition difference versus full analysis was −1.033 slides (95% bootstrap interval −1.180 to −0.877).

**What the comparison reveals.** Resource reduction came with worse held-out predictive performance: AUROC difference −0.034 (95% interval −0.065 to −0.003) and Brier difference +0.0085 (−0.0008 to +0.0196). The preview-ranked two-slide policy dominated stricter lookahead on slide count, AUROC and Brier in this run. The permissive planner was identical to preview-ranked single-slide acquisition. Neither result establishes superiority or non-inferiority; these findings identify where more sophisticated planning requires a better predictive transition model or a more suitable information structure. The 0.5 sensitivity threshold is illustrative, not clinical.

![Held-out synthetic cost-performance trade-off](results/test_tradeoff.png)

![Tuning cost-performance trade-off](results/tuning_tradeoff.png)

See [full metrics](results/metrics.csv), [paired bootstrap intervals](results/paired_bootstrap.csv), and [robustness scenarios](results/stress_tests.png).

## 6. Broader scientific applicability

| Domain | Decision unit | Costly observations | Potential decision objective |
|---|---|---|---|
| Digital pathology | Patient | Slide or region analysis | Prediction reliability under compute constraints |
| Drug discovery | Compound | In vitro and in vivo assays | Reduce uncertainty about developability under testing constraints |
| Biomarker research | Sample or patient | Molecular measurements | Prioritize informative follow-up measurements |
| Biomedical imaging research | Imaging case | Additional image analysis or modality | Balance predictive evidence against acquisition or processing cost |

Only the synthetic pathology problem is evaluated in this repository. Other domains are prospective applications of the shared mathematical abstraction, not demonstrated deployments. The scientific value of this abstraction is that it makes evidence acquisition explicit, testable and reproducible instead of relying entirely on fixed protocols or heuristic stopping rules. It is particularly relevant when the value of future observations depends on previously acquired information.

For an analytical example of when multi-step planning can have value beyond greedy selection, see [methodological perspective](docs/METHODOLOGICAL_PERSPECTIVE.md). For a rigorous pathway to real-data evaluation, see the [proposed validation protocol](docs/EXTERNAL_EVALUATION_PROTOCOL.md).

## 7. Reproduce the study

Tested with Python 3.13.5. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_experiment.py
```

The run regenerates data, metrics and plots. Seeds and operating points are stored in `results/configuration.json`. Package versions are pinned; small cross-platform numerical differences may occur. The supplied CI workflow has not been verified on GitHub.

| Location | Contents |
|---|---|
| `src/pathology.py` | Synthetic generator, historical probability model, Bellman solver, baseline policies |
| `run_experiment.py` | Reproducible tuning, evaluation, stress testing and visualization |
| `tests/` | Seven tests, including information-leakage and acquisition-constraint checks |
| `data/` | Generated patient/slide tables and data dictionary |
| `results/` | Metrics, acquisition traces, plots, paired intervals and run logs |
| `julia/` | Unexecuted native CEEDesigns.jl integration scaffold |
| `docs/` | Technical report, methodological perspective, and validation protocol |

## 8. References, attribution and research use

- Koyun et al. *Slide Selection Introduces Sampling-Induced Prediction Uncertainty in Digital Pathology AI: Evidence from Multi-Slide Breast Cancer Cohorts*. Cancers (2026). [DOI](https://doi.org/10.3390/cancers18162540).
- Bíma et al. *Cost-Aware Triage in Drug Discovery: A CEEDesigns.jl Case Study at MSD*. ECML PKDD 2026 proceedings. [DOI](https://doi.org/10.1007/978-3-032-37685-5_49).
- [CEEDesigns.jl upstream software](https://github.com/Merck/CEEDesigns.jl) and [documentation](https://merck.github.io/CEEDesigns.jl/stable/).

This is an independently scoped companion prototype inspired by published, team-developed methodology; no official affiliation, external endorsement or adoption is implied. The implementation and documentation were prepared with AI assistance and require scientific review. No upstream source code is copied in the companion implementation. No explicit redistribution license has been assigned to the companion code; confirm permissions and licensing before redistribution. Research use only, not for diagnosis or treatment.

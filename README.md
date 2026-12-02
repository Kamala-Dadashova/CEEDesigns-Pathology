# CEEDesigns-Pathology

### Making biomedical research more resource-efficient through mathematical decision science

**Adaptive information acquisition · Experimental design · Uncertainty reduction · Resource optimization**

> **The central question:** Given what we already know, which additional measurement is worth obtaining, and when do we have enough evidence to stop?

Biomedical research depends on acquiring evidence: running experimental assays, processing pathology images, measuring biomarkers, and characterizing biological systems. Each additional observation can improve scientific understanding, but it also consumes time, computational capacity, laboratory resources, or research funding. More information is not always more valuable information.

CEEDesigns-Pathology investigates how mathematical optimization can help scientists make these decisions systematically. It extends the *decision-making principles* of cost-efficient experimental design from drug discovery to multi-slide breast cancer digital pathology, where different tissue samples from the same patient can provide different predictive evidence.

Rather than developing another image classifier, this project explores an **intelligent decision layer for existing predictive workflows**: determine what to analyze next, anticipate the value of additional evidence, and decide when further acquisition is no longer justified by its expected benefit.

The long-term objective is to help biomedical researchers use finite resources more effectively while explicitly evaluating the reliability of the resulting scientific decisions.

**Research status:** Executed synthetic research prototype (v0.1.1 benchmark). Real-world validation, measured cost savings, and native Julia integration testing remain future work. This is not a clinical decision system.

## Why this matters

Scientific teams face two competing risks: acquiring too little information and making unreliable decisions, or acquiring more information than is needed and spending resources that could support other experiments, samples, or research programs.

For example, in digital pathology, a patient may have several whole-slide images. Processing every image can capture additional biological variation, but incurs additional computational work. Analyzing only one image is less resource-intensive but may miss relevant tissue heterogeneity. A uniform two-slide protocol provides a compromise, yet does not explicitly respond to the evidence already obtained for an individual case.

This problem extends beyond pathology. In pharmaceutical research, the analogous decision is whether another assay will meaningfully improve knowledge about a compound. In biomarker research, it is whether an additional molecular measurement will improve a prediction enough to justify the resources consumed.

**The opportunity is to move from fixed acquisition protocols toward evidence-adaptive research workflows.** If validated, such workflows could help research teams prioritize informative measurements, reduce avoidable analysis, make resource trade-offs transparent, and redirect capacity toward cases requiring further investigation. They could also reveal when collecting all available evidence is warranted or when a simpler strategy is sufficient.

## What the framework brings

| Research challenge | Decision-science contribution | Potential practical value |
|---|---|---|
| Limited computational or experimental resources | Explicit acquisition costs in the optimization objective | Prioritize work within a finite budget |
| Heterogeneous information needs | Case-specific acquisition and stopping policies | Direct more analysis toward uncertain cases |
| Redundant or complementary measurements | Conditional valuation of future observations | Avoid unnecessary repetition and identify informative combinations |
| Uncertain benefit of additional analysis | Compare expected prediction risk before and after acquisition | Make evidence requirements explicit |
| Opaque resource–performance trade-offs | Benchmark alternative policies against common endpoints | Support transparent, reproducible research planning |

A conventional prediction model estimates an outcome from information already available. The proposed decision layer addresses the complementary question of **which information should become available in the first place**. It is designed as a research methodology that can be evaluated alongside existing models rather than requiring their replacement. Integration with real pathology models is not yet implemented.

### Why consider multi-step planning?

| Approach | How it allocates resources | What it does not explicitly optimize |
|---|---|---|
| Analyze everything | Process every available observation | Whether the marginal information is worth its cost |
| Fixed-size or quality-ranked selection | Use a predefined budget or ranking | How new evidence changes the value of remaining measurements |
| Confidence-based stopping | Continue until a confidence threshold is reached | The expected value and cost of alternative future actions |
| Greedy selection | Select the largest immediate expected benefit | Benefits that emerge only through combinations of measurements |
| Multi-step cost-aware planning | Evaluate sequences of acquisitions and stopping decisions | Depends on a reliable transition model and incurs planning overhead |

Multi-step planning is especially relevant when two measurements are jointly informative even though either one alone contributes little. A greedy strategy may stop prematurely in such a setting. The [methodological perspective](docs/METHODOLOGICAL_PERSPECTIVE.md) provides an analytical example in which a two-step policy achieves a total risk-plus-cost objective of 0.08, compared with 0.25 for immediate stopping. This is a mathematical illustration of the potential value of lookahead, not an empirical pathology result.

More complex planning is not always beneficial. One purpose of this research is to identify when its added complexity is justified and when a simple baseline is the better operational choice.

## Digital pathology: a concrete biomedical use case

Published research on multi-slide breast cancer pathology documents that selecting different tissue slides from the same patient can change molecular predictions. Aggregating multiple slides improved performance in the studied cohorts ([Koyun et al., 2026](https://doi.org/10.3390/cancers18162540)). This motivates a natural follow-up question: **can a patient-specific analysis strategy identify how much additional evidence is worth acquiring?**

The prototype investigates this question using a synthetic HER2-like binary prediction task. Each patient has multiple simulated slide observations, with variation in quality, correlated signals and discordant sampling. The policy uses historical patterns to decide whether to acquire another observation or stop.

```mermaid
flowchart TD
    A[Available pathology slides] --> B[Analyze initial slide]
    B --> C[Update prediction and uncertainty]
    C --> D[Estimate expected value and cost of remaining evidence]
    D --> E{Is additional acquisition justified?}
    E -->|Yes| F[Select next slide]
    F --> C
    E -->|No or budget exhausted| G[Return prediction, residual uncertainty and resource use]
```

In this study, acquisition means processing an existing simulated slide, not collecting tissue or making a clinical testing decision.

## What the computational study demonstrates

The repository contains an executed, reproducible benchmark using separate synthetic development (3,200 patients), tuning (1,200 patients), and primary test (122 patients, 400 slide observations) cohorts. All acquisition policies use a shared probability model so that their resource decisions can be compared without changing the underlying predictor.

### Adaptive allocation is computationally feasible

| Exhaustive analysis | Multi-step adaptive analysis | Synthetic resource difference |
|---:|---:|---:|
| 400 slide analyses | 274 slide analyses | **126 fewer analyses (31.5%)** |

The stricter exploratory adaptive policy stopped before exhausting the available slides for 83 of 122 synthetic patients (68.0%). It selected between one and five slides depending on accumulated evidence. This demonstrates that the formulation can implement case-specific acquisition rather than impose a uniform evidence budget.

### Resource efficiency must be evaluated together with reliability

| Acquisition strategy | Mean slides per patient ↓ | AUROC ↑ | Brier score ↓ |
|---|---:|---:|---:|
| Random one slide | 1.00 | 0.699 | 0.1874 |
| Preview-ranked one slide | 1.00 | 0.775 | 0.1627 |
| Random two slides | 2.00 | 0.783 | 0.1656 |
| Preview-ranked two slides | 2.00 | 0.796 | 0.1621 |
| All available slides | 3.28 | 0.794 | 0.1625 |
| Confidence stopping (stricter) | 2.38 | 0.762 | 0.1649 |
| Greedy planning (stricter) | 1.73 | 0.757 | 0.1635 |
| Multi-step planning (stricter) | 2.25 | 0.760 | 0.1709 |

![Held-out synthetic cost-performance trade-off](results/test_tradeoff.png)

**The key finding is a measurable trade-off, not demonstrated superiority.** The adaptive policy used fewer simulated acquisitions than exhaustive processing, but had worse AUROC and Brier score. The preview-ranked two-slide baseline used 244 acquisitions (39% fewer than exhaustive processing) and had better point estimates of both AUROC and Brier score than the multi-step policy in this run. This illustrates why strong baseline comparisons matter: the optimal research strategy may be simpler than anticipated.

The permissive multi-step operating point selected one slide for every patient and matched preview-ranked single-slide acquisition. The stricter operating point is exploratory and missed its tuning guardrails on the test cohort. Paired bootstrap intervals for stricter lookahead versus all slides were −1.033 slides per patient (95% interval −1.180 to −0.877), −0.034 AUROC (−0.065 to −0.003), and +0.0085 Brier score (−0.0008 to +0.0196). No non-inferiority or clinical safety claim is made.

One acquisition unit denotes one simulated processed slide, not a measured dollar cost or elapsed processing time. No actual patient data, images or trained clinical models were used. The study establishes a foundation for testing adaptive decision policies and improving their predictive transition models, not proof of realized biomedical or economic benefits.

[Full benchmark results](results/metrics.csv) · [Paired uncertainty estimates](results/paired_bootstrap.csv) · [Tuning analysis](results/tuning_tradeoff.png) · [Robustness analysis](results/stress_tests.png) · [Technical report](docs/TECHNICAL_REPORT.md)

## Broader relevance to biomedical research

The underlying problem is not specific to slides or a particular machine-learning architecture. It occurs whenever useful information is partially observed, observations have acquisition costs, and decisions can be updated as evidence accumulates.

| Application domain | Decision to optimize | Potential downstream value if validated |
|---|---|---|
| Pharmaceutical and biotechnology R&D | Which assay to run next for a compound | More focused experimental programs and better use of testing capacity |
| Digital pathology | Which additional slide to process, and when to stop | More targeted computational analysis and explicit prediction–resource trade-offs |
| Biomarker and precision-medicine research | Which molecular measurements to prioritize | Better allocation of limited sample material and analytical effort |
| Biomedical imaging research | Which additional image, region or analysis to acquire | More efficient use of imaging and computational resources |

The existing [CEEDesigns.jl](https://github.com/Merck/CEEDesigns.jl) framework has been studied in a pharmaceutical assay-triage pilot. This companion prototype investigates whether related mathematical principles can be adapted to a distinct biomedical setting. It does not validate the full upstream framework or demonstrate use in the other proposed domains.

The broader research opportunity is to establish a transferable methodology for evaluating **the value of information before spending resources to obtain it**. A validated approach could support researchers across institutions and disciplines in designing more selective, transparent and resource-aware workflows. The practical benefit must be established independently in each application.

## Mathematical foundation

Let $s$ denote the current evidence, $p(s)=P(Y=1\mid s)$ the posterior probability of the target, and $R(s)=p(s)(1-p(s))$ the conditional Bayes risk under Brier loss. A policy $\pi$ chooses which available observation to acquire or when to stop, balancing expected terminal risk with acquisition cost:

$$
\min_{\pi}\;\mathbb{E}_{\pi}\left[R(s_T)+\lambda\sum_{j\in A_T}c_j\right].
$$

The finite-horizon Bellman recursion compares stopping against all possible next observations:

$$
V(s)=\min\left\{R(s),\;\min_{j\notin A_s}\left[\lambda c_j+\sum_z P(Z_j=z\mid s)V(s\cup\{j:z\})\right]\right\}.
$$

The prototype estimates coherent posterior probabilities and transitions from a smoothed historical joint distribution and uses exact dynamic programming for small discrete state spaces. The benchmark uses unit slide costs and requires at least one observation. The general formulation accommodates heterogeneous costs.

The upstream Julia framework uses similarity-weighted historical cases and Monte Carlo tree search. The executed Python prototype is a related finite-state implementation, **not a port or benchmark of the native Julia package**. See the [technical report](docs/TECHNICAL_REPORT.md), [methodological perspective](docs/METHODOLOGICAL_PERSPECTIVE.md) and [Julia integration notes](julia/README.md).

## Pathway to real-world impact

| Research milestone | Status |
|---|---|
| Formulate a cross-domain resource-aware acquisition problem | Completed in prototype |
| Implement and execute synthetic experiments with competing policies | Completed |
| Quantify acquisition, discrimination, probabilistic prediction error and limitations | Completed for synthetic benchmark; detailed calibration assessment remains needed |
| Improve conditional prediction and benchmark native CEEDesigns.jl | Planned; Julia scaffold not executed |
| Evaluate frozen pathology-model outputs with independent patient-level data and predefined criteria | Proposed |
| Measure actual processing costs, planning overhead and reliable operating points | Proposed |
| Independently reproduce results and evaluate transferability across biomedical settings | Proposed |

The next step is a retrospective real-data study using existing trained pathology models, genuinely available pre-acquisition metadata and independent patient-level evaluation. See the [validation protocol](docs/EXTERNAL_EVALUATION_PROTOCOL.md). No institutional collaboration, external endorsement, or deployment is claimed.

## Reproduce the research

Tested with Python 3.13.5. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_experiment.py
```

The run regenerates the synthetic data, metrics and figures. Seeds and operating points are recorded in `results/configuration.json`. Dependency versions are pinned; small cross-platform numerical differences may occur. The supplied GitHub CI workflow has not been verified remotely.

| Location | Contents |
|---|---|
| `src/pathology.py` | Synthetic data generator, historical probability model, Bellman solver and acquisition policies |
| `run_experiment.py` | Tuning, held-out evaluation, stress tests and visualization |
| `tests/` | Seven computational tests, including leakage and acquisition constraints |
| `data/` | Synthetic patient/slide data and data dictionary |
| `results/` | Numerical results, policy traces, figures, intervals and logs |
| `julia/` | Unexecuted native CEEDesigns.jl integration scaffold |
| `docs/` | Technical report, methodological perspective and validation protocol |

## References and attribution

- Koyun et al. *Slide Selection Introduces Sampling-Induced Prediction Uncertainty in Digital Pathology AI: Evidence from Multi-Slide Breast Cancer Cohorts*. Cancers (2026). [DOI](https://doi.org/10.3390/cancers18162540).
- Bíma et al. *Cost-Aware Triage in Drug Discovery: A CEEDesigns.jl Case Study at MSD*. ECML PKDD 2026 proceedings. [DOI](https://doi.org/10.1007/978-3-032-37685-5_49).
- [CEEDesigns.jl upstream software](https://github.com/Merck/CEEDesigns.jl) and [documentation](https://merck.github.io/CEEDesigns.jl/stable/).

This independently scoped companion prototype is inspired by published, team-developed methodology. No official affiliation, external endorsement or adoption is implied. Implementation and documentation were prepared with AI assistance and require scientific review. No upstream source code is copied into the companion implementation. No explicit redistribution license has been assigned; confirm permissions and licensing before redistribution. Research use only; not for diagnosis or treatment.

# CEEDesigns-Pathology

### Making biomedical research more resource-efficient through mathematical decision science

**Research prototype | v0.2 README refresh | Synthetic benchmark**

<p align="left">
  <img alt="Research status" src="https://img.shields.io/badge/status-research%20prototype-0f766e">
  <img alt="Data type" src="https://img.shields.io/badge/data-synthetic-2563eb">
  <img alt="Focus" src="https://img.shields.io/badge/focus-sequential%20information%20acquisition-7c3aed">
</p>

> **Core idea:** This project is not primarily about building another predictive model. It is about deciding **what evidence is worth acquiring next** and **when additional evidence is no longer worth its cost**.

Biomedical research depends on evidence acquisition: running assays, processing slides, measuring biomarkers, and analyzing images. These actions consume time, compute, laboratory capacity, and funding. Yet many workflows still use fixed acquisition rules even when the value of additional evidence depends strongly on what is already known.

CEEDesigns-Pathology studies this problem as a **sequential decision problem under uncertainty**. Using multi-slide breast cancer digital pathology as a concrete benchmark, it evaluates whether evidence acquisition can be made more deliberate, transparent, and resource-aware.

---

## Why this repository matters

![Why this research matters](assets/value_proposition.svg)

### The practical value

This repository explores a mathematical framework that can help researchers:

- **allocate measurement effort more intelligently**, rather than treating every case the same;
- **quantify the trade-off between predictive reliability and resource use**;
- **separate the value of the acquisition policy from the value of the prediction model**;
- **identify when a simple baseline is already sufficient** and when more elaborate planning may be justified;
- **make acquisition decisions explicit and reproducible**, rather than relying only on intuition or rigid rules.

These are potential scientific and operational benefits. The current repository provides a **reproducible synthetic proof of concept**, not evidence of clinical deployment or superiority in real-world practice.

> **Research status:** The Python proof of concept has been executed on synthetic data. Native CEEDesigns.jl integration is included only as an unexecuted scaffold. The benchmark demonstrates adaptive acquisition and quantifies trade-offs; it does **not** establish clinical validity, superiority over simple baselines, or external adoption.

---

## 1. The scientific problem

Multi-slide pathology presents a fundamental information-acquisition challenge. Different slides from the same patient may provide different predictive evidence because of tissue heterogeneity and sampling variability. Processing every available slide may improve reliability, but it also increases computational and analytic burden. Processing too few slides may leave useful information unexamined.

[Koyun et al. (2026)](https://doi.org/10.3390/cancers18162540) showed that slide selection can materially affect prediction uncertainty in digital pathology. This repository addresses the complementary decision problem:

> Given the evidence already collected, **should we acquire more information, which observation should we acquire next, and when should we stop?**

That same mathematical question appears across many biomedical settings whenever observations are costly, partially observed, statistically dependent, and decision-relevant.

---

## 2. What this methodology adds beyond standard prediction workflows

| Approach | What it does | Main limitation |
|---|---|---|
| Exhaustive acquisition | Analyze everything | Does not optimize marginal value of additional evidence |
| Fixed-size acquisition | Apply the same budget to every case | Ignores case-specific uncertainty |
| Preview-ranked acquisition | Use inexpensive metadata to rank observations | Quality is not the same as conditional information value |
| Confidence-based stopping | Stop when current confidence is high | Does not directly estimate the value of future observations |
| Greedy acquisition | Optimize immediate expected risk reduction | May miss complementary multi-step information |
| **Multi-step cost-aware planning** | Evaluate future trajectories, costs, and stopping decisions jointly | Requires a reliable conditional transition model |

The distinctive contribution is that evidence acquisition becomes a **mathematical decision layer** placed on top of a predictive workflow. The prediction model estimates what the current evidence implies. The acquisition policy decides whether obtaining more evidence is worthwhile.

---

## 3. Visual overview of the workflow

![Sequential decision workflow](assets/workflow.svg)

The framework uses historical data to model how observations relate to the target outcome. For a new case, it repeatedly compares two actions:

1. **stop now** and accept the current uncertainty, or
2. **acquire another observation** and pay its resource cost.

This continues until the expected benefit of further acquisition is no longer justified.

---

## 4. Mathematical framework

Let a state $s$ represent the evidence currently acquired for one case. Let

$$
p(s) = P(Y=1 \mid s)
$$

be the posterior probability of a binary target outcome. Under Brier loss, the conditional Bayes risk is

$$
R(s) = p(s)\bigl(1-p(s)\bigr).
$$

The acquisition policy minimizes expected terminal risk plus a penalty on acquisition cost:

$$
\min_{\pi}\; \mathbb{E}_{\pi}\!\left[ R(s_T) + \lambda \sum_{j \in A_T} c_j \right].
$$

The finite-horizon Bellman recursion compares stopping with every available next acquisition:

$$
V(s) = \min\Bigl(
R(s),
\min_{j \notin A_s}\bigl[
\lambda c_j + \sum_z P(Z_j=z \mid s)\, V\bigl(s \cup \{j:z\}\bigr)
\bigr]
\Bigr).
$$

If your Markdown renderer still struggles with LaTeX, the same idea in plain language is:

```text
Value of current state = minimum of
  (a) stopping now, versus
  (b) acquiring one more observation and paying its cost,
      then averaging the future value over possible outcomes.
```

The implemented model estimates posterior probabilities and conditional transitions from a smoothed historical joint distribution, preserves dependence among observations, and solves the small discrete problem exactly by dynamic programming.

The upstream [CEEDesigns.jl](https://github.com/Merck/CEEDesigns.jl) software uses case-guided similarity weighting and Monte Carlo tree search. The Python implementation here is a related finite-state companion formulation, **not** a port or benchmark of the native Julia package. See [technical details](docs/TECHNICAL_REPORT.md) and [native integration notes](julia/README.md).

---

## 5. Benchmark design

| Population | Synthetic patients | Purpose |
|---|---:|---|
| Development | 3,200 | Estimate historical conditional distributions |
| Tuning | 1,200 | Select acquisition penalties and operating points |
| Primary test | 122 | Evaluate policies on 400 simulated slide observations |

The simulation includes within-patient correlation, slide-quality heterogeneity, discordant sampling, and noisy scores. Additional stress tests examine weaker signal, stronger dependence, and score distribution shift.

No real patient records, actual whole-slide images, or trained pathology models are used in this repository. The test cohort only mirrors the aggregate sample size of the motivating publication.

---

## 6. Results: what the benchmark shows

### Key takeaways

- Under the stricter exploratory operating point, multi-step planning processed **274 rather than 400** simulated slide analyses.
- That corresponds to **126 fewer acquisitions**, or **31.5% fewer processed slides** than exhaustive analysis.
- The policy stopped before exhaustive acquisition for **83 of 122 patients (68.0%)**.
- It selected between **one and five** slides depending on the evidence already available.
- However, in this benchmark, the stricter multi-step planner did **not** outperform the strongest simple baseline on held-out predictive metrics.

### Comparative results

| Policy | Mean slides ↓ | Slides avoided vs all | AUROC ↑ | Brier ↓ | Sensitivity at 0.5 ↑ |
|---|---:|---:|---:|---:|---:|
| Random one slide | 1.000 | 69.5% | 0.699 | 0.1874 | 0.342 |
| Preview-ranked one slide | 1.000 | 69.5% | 0.775 | 0.1627 | 0.500 |
| Random two slides | 2.000 | 39.0% | 0.783 | 0.1656 | 0.421 |
| Preview-ranked two slides | 2.000 | 39.0% | **0.796** | **0.1621** | 0.447 |
| All slides | 3.279 | 0.0% | 0.794 | 0.1625 | 0.500 |
| Confidence stopping (stricter) | 2.377 | 27.5% | 0.762 | 0.1649 | 0.500 |
| Greedy acquisition (stricter) | 1.730 | 47.3% | 0.757 | 0.1635 | 0.447 |
| Multi-step lookahead (stricter) | 2.246 | 31.5% | 0.760 | 0.1709 | 0.395 |

### Why this is still scientifically useful

This repository demonstrates **feasibility**, not dominance. The value of the benchmark is that it makes the acquisition trade-off measurable:

- it shows that adaptive acquisition can be implemented reproducibly;
- it quantifies where resource savings arise;
- it reveals when a simpler heuristic is stronger;
- and it clarifies what must improve for multi-step planning to become more competitive.

That is a meaningful research outcome because it turns a vague methodological claim into a testable, inspectable framework.

![Held-out synthetic cost-performance trade-off](results/test_tradeoff.png)

![Tuning cost-performance trade-off](results/tuning_tradeoff.png)

See [full metrics](results/metrics.csv), [paired bootstrap intervals](results/paired_bootstrap.csv), and [robustness scenarios](results/stress_tests.png).

---

## 7. Broader scientific relevance

![Generalizable decision problem](assets/applications.svg)

| Domain | Decision unit | Costly observations | Example objective |
|---|---|---|---|
| Digital pathology | Patient | Slide or region analysis | Improve prediction reliability under compute constraints |
| Drug discovery | Compound | In vitro and in vivo assays | Reduce uncertainty about developability under testing constraints |
| Biomarker research | Sample or patient | Molecular measurements | Prioritize informative follow-up measurements |
| Biomedical imaging research | Imaging case | Additional image analysis or modality | Balance predictive evidence against acquisition or processing cost |

Only the synthetic pathology problem is evaluated here. Other domains are **prospective applications of the same mathematical abstraction**, not demonstrated deployments in this repository.

For an analytical example of why multi-step planning can, in principle, outperform greedy acquisition, see [METHODOLOGICAL_PERSPECTIVE.md](docs/METHODOLOGICAL_PERSPECTIVE.md). For a structured pathway to real-data evaluation, see the [validation protocol](docs/EXTERNAL_EVALUATION_PROTOCOL.md).

---

## 8. Repository contents

| Location | Contents |
|---|---|
| `src/pathology.py` | Synthetic generator, historical probability model, Bellman solver, and baseline policies |
| `run_experiment.py` | Reproducible tuning, evaluation, stress testing, and visualization |
| `tests/` | Seven tests, including information-leakage and acquisition-constraint checks |
| `data/` | Generated patient/slide tables and data dictionary |
| `results/` | Metrics, acquisition traces, plots, paired intervals, and run logs |
| `julia/` | Unexecuted native CEEDesigns.jl integration scaffold |
| `docs/` | Technical report, methodological perspective, and validation protocol |
| `assets/` | Value diagrams and workflow visuals used in the README |

---

## 9. Reproduce the study

Tested with Python 3.13.5. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_experiment.py
```

The run regenerates synthetic data, metrics, and plots. Seeds and operating points are stored in `results/configuration.json`. Package versions are pinned; small cross-platform numerical differences may occur.

---

## 10. References, attribution, and research-use statement

- Koyun et al. *Slide Selection Introduces Sampling-Induced Prediction Uncertainty in Digital Pathology AI: Evidence from Multi-Slide Breast Cancer Cohorts*. *Cancers* (2026). [DOI](https://doi.org/10.3390/cancers18162540).
- Bíma et al. *Cost-Aware Triage in Drug Discovery: A CEEDesigns.jl Case Study at MSD*. ECML PKDD 2026 proceedings. [DOI](https://doi.org/10.1007/978-3-032-37685-5_49).
- [CEEDesigns.jl upstream software](https://github.com/Merck/CEEDesigns.jl) and [documentation](https://merck.github.io/CEEDesigns.jl/stable/).

This is an independently scoped companion prototype inspired by published, team-developed methodology; no official affiliation, external endorsement, or adoption is implied. The implementation and documentation were prepared with AI assistance and require scientific review. Native Julia integration remains unexecuted. No explicit redistribution license has been assigned to the companion code; confirm permissions and licensing before redistribution. Research use only, not for diagnosis or treatment.

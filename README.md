# CEEDesigns-Pathology

### Adaptive information acquisition for resource-efficient biomedical research

**Research focus:** Mathematical experimental design · Sequential decision-making · Predictive uncertainty · Resource optimization

## Research overview

Biomedical research has two interconnected challenges: making reliable predictions from available evidence and deciding how much additional evidence is worth acquiring. The second challenge becomes particularly important when each experiment, molecular measurement, or image analysis consumes limited computational capacity, time, or research funding. Acquiring too little information can compromise reliability; acquiring everything can consume resources that might be better directed elsewhere.

**CEEDesigns-Pathology investigates a mathematical decision layer that determines what evidence to acquire next, how to allocate measurement effort across individual cases, and when further acquisition is no longer justified by its expected value.** Rather than replacing existing predictive models, it complements them with an explicit, cost-aware acquisition policy.

The research extends the decision principles of [CEEDesigns.jl](https://github.com/Merck/CEEDesigns.jl), originally developed for cost-efficient experimental design in drug discovery, to a distinct biomedical problem: adaptive analysis of multiple breast cancer pathology slides. The central contribution is a transferable formulation that connects predictive uncertainty, conditional information value, and acquisition costs within a sequential optimization problem.

![Research challenge, mathematical approach and practical objective](assets/value_proposition.png)

**Evidence scope.** Version 0.1 is a reproducible Python research prototype evaluated on synthetic data (3,200 development patients, 1,200 tuning patients, and 122 test patients with 400 slide observations). It demonstrates computational feasibility and exposes the resource–performance trade-off, but has not established clinical validity, external adoption, or superiority over strong baselines. Native Julia integration is an unexecuted scaffold. The results below refer to this benchmark.

## 1. Scientific problem and significance

Digital pathology offers an important example of the cost of information. Different tissue sections from a patient may provide different evidence because of biological heterogeneity and sampling variability. Whole-slide image processing may require tiling, feature extraction and model inference; analyzing all slides can provide a more comprehensive representation, but adds computational work. A fixed one-slide or two-slide protocol, by contrast, may be insufficient for a difficult or heterogeneous case.

[Koyun et al. (2026)](https://doi.org/10.3390/cancers18162540) investigated slide-selection-induced prediction uncertainty across six multiple-instance learning architectures. Their findings motivate a complementary question: **can the acquisition policy determine, for each individual case, whether additional slides warrant analysis and which available slide to examine next?**

Answering this question is distinct from training a more accurate classifier. A classifier estimates an outcome conditional on the available data. An acquisition policy evaluates whether obtaining additional data is worth its incremental cost. In biomedical research, this distinction is important because the quality of scientific decisions depends both on predictive modeling and on the way evidence is collected.

### Research objectives

| Scientific question | Research objective |
|---|---|
| How much evidence is needed? | Learn patient-specific acquisition and stopping decisions rather than imposing a uniform budget. |
| Which measurement is informative? | Estimate the conditional value of unobserved evidence given observations already acquired. |
| What is the cost of confidence? | Quantify predictive risk against measurement effort using a reproducible cost–performance comparison. |
| When is more complex planning justified? | Compare multi-step optimization with strong simple policies and characterize the conditions under which lookahead is valuable. |

## 2. Methodological contribution

The framework integrates historical information, a probabilistic outcome model, and finite-horizon decision optimization. At each stage, it compares the risk of stopping with the expected cost and predictive value of additional observations. This makes information acquisition an explicit, auditable mathematical decision rather than a fixed preprocessing rule.

![Sequential acquisition policy with separate acquire and stop branches](assets/workflow.png)

The acquisition action reveals a previously unobserved slide score. The model updates the posterior using only acquired information and inexpensive preview rankings available before full processing. The acquisition policy then evaluates the next decision. The present implementation addresses the analysis of available digital slides, not the physical collection of tissue or a clinical treatment decision.

### Why compare multi-step planning with simpler approaches?

| Acquisition strategy | Decision principle | Capability or limitation |
|---|---|---|
| Exhaustive analysis | Process all available slides | Provides a full-information reference; no selective stopping. |
| Fixed-size selection | Use the same number of slides for every case | Operationally simple; cannot adapt the budget to individual evidence. |
| Preview-ranked selection | Prioritize inexpensive quality metadata | Strong practical baseline; quality is not necessarily conditional information value. |
| Confidence stopping | Stop when current predictive risk crosses a threshold | Adapts the budget but does not explicitly value future measurements. |
| Greedy optimization | Select the largest immediate expected risk reduction net of cost | Computationally attractive; can miss benefits requiring multiple observations. |
| Multi-step optimization | Optimize acquisition and stopping over future evidence trajectories | Accounts for complementary evidence and sequential consequences; depends on model fidelity and planning cost. |

The advantage of the decision-theoretic formulation is not an assumption of superior predictions. It is the ability to compare these strategies under a shared objective and establish **when additional planning is warranted, and when a simpler acquisition policy is sufficient.**

### When lookahead has mathematical value

Suppose three independent fair binary observations define a target by parity (XOR), and the first observation is already known. Either remaining observation alone leaves the target uncertain, whereas both together determine it. With a Brier risk of 0.25 and an acquisition penalty of 0.04 per observation, greedy stopping chooses no additional measurement; a two-step policy sees a lower total expected objective by acquiring both.

![Analytical example of complementary measurements and the value of lookahead](assets/lookahead_value.png)

This is a mathematical counterexample demonstrating why immediate information gain need not capture the value of a sequence. It does not assert that pathology slide outcomes follow a parity relationship. The corresponding empirical research question is whether sufficiently informative complementary measurements exist in biomedical workflows and whether a learned transition model can identify them reliably.

## 3. Mathematical framework

Let `s` denote the current state, containing the acquired rank–score pairs, available observations and the evidence needed for decision-making. For a binary target Y, the posterior probability is `p(s) = P(Y = 1 | s)`. Under squared prediction loss (Brier loss), the conditional Bayes risk is `R(s) = p(s)(1 − p(s))`.

The objective is to minimize expected terminal risk and accumulated acquisition cost. Bellman's principle of optimality gives a finite-horizon recursion comparing immediate termination with the expected optimal future value of every available acquisition.

![Mathematical objective and Bellman recursion](assets/bellman_equations.png)

Here, π is the acquisition policy; A(s) is the set of acquired observations (written A_s in the equation); c_j denotes acquisition cost; λ controls the risk–cost trade-off; and Z_j is the outcome of the candidate measurement. In the recursion, s ∪ {(j,z)} is the updated state after acquiring observation j with result z. At a terminal state, the value is R(s). The implementation requires at least one observation before stopping and uses unit slide costs; heterogeneous costs are supported by the general mathematical formulation.

The probability model estimates a smoothed joint distribution of the target and discretized slide outcomes, conditional on the number of available slides. Historical cases are aligned by inexpensive preview ranks, not arbitrary slide identities. Conditioning the same joint law yields both the posterior predictive probability and the transition distribution for unobserved scores. This preserves statistical dependence and avoids treating observations from the same patient as independent evidence.

For the small discrete state space in this benchmark, exact dynamic programming with caching is feasible. Greedy planning uses one-step lookahead, while the full planner evaluates the remaining horizon. The upstream CEEDesigns.jl package instead uses case-guided similarity weighting and Monte Carlo tree search; this companion implementation is a related finite-state formulation, not a port or execution benchmark of the Julia software.

<details>
<summary>Equation source (plain LaTeX) and technical references</summary>

```tex
\min_{\pi} \mathbb{E}_{\pi}[R(s_T)+\lambda\sum_{j\in A_T} c_j]

V(s)=\min\{R(s),\min_{j\notin A_s}[\lambda c_j
+\sum_z P(Z_j=z\mid s)V(s\cup\{(j,z)\})]\}
```

See the [technical report](docs/TECHNICAL_REPORT.md), [methodological perspective](docs/METHODOLOGICAL_PERSPECTIVE.md), and [native integration notes](julia/README.md) for the probability model, solver, analytical example and integration scope.

</details>

## 4. What has been accomplished

The completed implementation establishes a reproducible experimental infrastructure for investigating adaptive information acquisition. It includes patient-specific acquisition traces, a shared probability model, exact sequential optimization, multiple baseline policies, operating-point tuning, paired patient-level uncertainty estimates, and robustness checks under weaker signals, stronger within-patient correlations and score shifts.

The development, tuning and test populations are separated. Unobserved slide scores and target labels are not made available to the acquisition policy. The stricter operating point was introduced after inspection of the initial experiment, so its test analysis is exploratory rather than a confirmatory validation. Seven computational tests cover key aspects of the implementation, including acquisition constraints and information leakage.

## 5. Quantitative findings: resource consumption versus predictive reliability

![Measured acquisition outcomes with the associated loss of predictive performance](assets/benchmark_summary.png)

The stricter multi-step policy processed 274 of 400 available observations, avoiding 126 slide analyses (31.5%) relative to exhaustive processing. It allocated between one and five slides per patient and stopped before exhaustive acquisition for 83 of 122 patients. This is a direct demonstration of adaptive resource allocation in the benchmark, not a measured reduction in dollars, clinical workload or end-to-end processing time.

![Observed distribution of the number of slides analyzed under the stricter policy](assets/acquisition_distribution.png)

### Comparative evaluation

All acquisition policies are evaluated with the same historical probability model and patient cohort. Brier score evaluates probabilistic prediction accuracy (lower is better); AUROC evaluates discrimination (higher is better).

| Policy | Mean slides ↓ | Slides avoided vs full | AUROC ↑ | Brier ↓ | Sensitivity at 0.5 ↑ |
|---|---:|---:|---:|---:|---:|
| Random one slide | 1.000 | 69.5% | 0.699 | 0.1874 | 0.342 |
| Preview-ranked one slide | 1.000 | 69.5% | 0.775 | 0.1627 | 0.500 |
| Random two slides | 2.000 | 39.0% | 0.783 | 0.1656 | 0.421 |
| Preview-ranked two slides | 2.000 | 39.0% | **0.796** | **0.1621** | 0.447 |
| All slides | 3.279 | 0.0% | 0.794 | 0.1625 | 0.500 |
| Permissive lookahead | 1.000 | 69.5% | 0.775 | 0.1627 | 0.500 |
| Confidence stopping (stricter) | 2.377 | 27.5% | 0.762 | 0.1649 | 0.500 |
| Greedy (stricter) | 1.730 | 47.3% | 0.757 | 0.1635 | 0.447 |
| Multi-step lookahead (stricter) | 2.246 | 31.5% | 0.760 | 0.1709 | 0.395 |

![Comparison of Brier score and AUROC versus mean acquisition cost, with identical permissive policies grouped](results/test_tradeoff.png)

### Interpretation and scientific value

The experiment resolves an important feasibility question: a sequential policy can assign different evidence budgets to individual cases, while making the cost–prediction trade-off quantitatively measurable. For the stricter lookahead policy, the paired difference relative to exhaustive analysis was −1.033 slides per patient (95% bootstrap interval −1.180 to −0.877). The savings came with worse predictive performance: AUROC difference −0.034 (−0.065 to −0.003), Brier difference +0.0085 (−0.0008 to +0.0196). Both exploratory tuning guardrails were missed on the primary test.

The strongest simple comparator, preview-ranked two-slide selection, used 39.0% fewer slide analyses than exhaustive acquisition and achieved marginally better point estimates of AUROC and Brier score. It also used fewer slides and achieved better point estimates than stricter lookahead. These differences are not proof of superiority or non-inferiority. The permissive planner collapsed to preview-ranked single-slide selection, showing that a sophisticated solver is not automatically necessary.

**This is the actionable research finding:** the framework exposes the operating conditions under which selective acquisition is feasible, identifies a strong low-complexity alternative, and reveals where richer conditional outcome models or better acquisition objectives are needed before multi-step planning can provide incremental value. The computational evidence supports further investigation of decision-aware resource allocation, not claims that prediction reliability has already improved.

[Full metrics](results/metrics.csv) · [Paired bootstrap intervals](results/paired_bootstrap.csv) · [Operating-point sensitivity](results/tuning_tradeoff.png) · [Robustness comparisons](results/stress_tests.png)

## 6. Broader scientific and practical significance

![Shared decision abstraction across four biomedical research domains](assets/applications.png)

The general problem is not specific to pathology. A scientist who must decide which assay, biomarker measurement, or image analysis to perform next faces the same mathematical challenge: allocate finite resources to observations whose information value depends on the evidence already collected. The approach offers a research pathway for making those choices explicit, reproducible and comparable across policies.

Potential downstream benefits include reducing redundant computational or experimental effort, directing resources toward cases where uncertainty is consequential, and improving the transparency of measurement planning. These are prospective benefits; transfer to other applications requires domain-specific measurements, costs, probability models, and validation. Only the pathology benchmark is evaluated here.

## 7. Research direction and next milestones

The current findings establish a foundation for a more demanding research program. The next phase is to test the conditions under which the mathematical approach can produce meaningful incremental value beyond strong simple baselines.

| Research direction | Planned technical work | Evidence of success |
|---|---|---|
| Improve conditional outcome modeling | Replace coarse score bins with richer slide representations; evaluate calibration, heterogeneity and distribution shift. | Better held-out conditional predictions and reliable uncertainty estimates. |
| Improve acquisition decisions | Study complementary versus redundant information; compare adaptive policies at matched budgets, and assess cost-sensitive objectives with sensitivity guardrails. | A favorable cost–performance frontier on a fresh prespecified test cohort. |
| Integrate upstream software | Adapt the native Julia planner and benchmark against the exact finite-state reference. | Tested reproducible implementation and agreement on small reference problems. |
| Evaluate operational value | Measure feature-extraction, inference, preview and planning overhead rather than equating every slide with identical compute cost. | End-to-end resource accounting with uncertainty estimates. |
| Conduct real-data validation | Use authorized multi-slide model outputs, patient-level labels and inexpensive preview metadata; integrate subset-level inference with frozen models. | Independently reproducible comparisons with clinically meaningful evaluation criteria. |

These are planned research milestones, not completed work. The [validation protocol](docs/EXTERNAL_EVALUATION_PROTOCOL.md) specifies the proposed retrospective evaluation and methodological safeguards.

## 8. Reproducibility

From the repository root (Python 3.13.5 was used for the original experiment):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_experiment.py
```

To regenerate publication-style figures from existing results without rerunning the experiment:

```bash
python render_figures.py
```

| Location | Contents |
|---|---|
| `src/pathology.py` | Data generator, conditional probability model, decision solver and baselines |
| `run_experiment.py` | Tuning, held-out evaluation, robustness scenarios and paired uncertainty estimates |
| `render_figures.py` | Reproducible static research diagrams and benchmark figures |
| `tests/` | Computational tests |
| `data/` | Generated data and dictionary |
| `results/` | Metrics, acquisition traces, configuration, plots and run logs |
| `julia/` | Native integration scaffold |
| `docs/` | Technical report, analytical perspective and validation protocol |

## 9. References and research-use statement

- Koyun et al. *Slide Selection Introduces Sampling-Induced Prediction Uncertainty in Digital Pathology AI: Evidence from Multi-Slide Breast Cancer Cohorts*. Cancers (2026). [DOI](https://doi.org/10.3390/cancers18162540).
- Bíma et al. *Cost-Aware Triage in Drug Discovery: A CEEDesigns.jl Case Study at MSD*. ECML PKDD 2026 proceedings. [DOI](https://doi.org/10.1007/978-3-032-37685-5_49).
- [CEEDesigns.jl upstream repository](https://github.com/Merck/CEEDesigns.jl) and [documentation](https://merck.github.io/CEEDesigns.jl/stable/).

This companion research prototype is inspired by published, team-developed methodology. No official institutional affiliation, endorsement or adoption is implied. Implementation and documentation were prepared with AI assistance and require scientific review. No explicit redistribution license has been assigned to the companion code; confirm permissions and licensing before redistribution. Research use only; not for diagnosis or treatment.

# Adaptive information acquisition in breast cancer digital pathology

**Technical report | v0.1.0 | December 2, 2026 | Synthetic feasibility only**

## Abstract

We implemented a finite-state, case-guided sequential experimental design prototype motivated by CEEDesigns.jl and the multi-slide pathology study by Koyun et al. The executed benchmark uses exclusively synthetic patient-level data. Under a stricter exploratory operating-point rule, multi-step lookahead processed 274 of 400 simulated slides (31.5% fewer than full acquisition), but discrimination and Brier performance worsened relative to full acquisition and a simple preview-ranked two-slide baseline dominated it. This establishes computational feasibility, not clinical validity or superiority. An external retrospective study with actual frozen model outputs is required.

## 1. Source research and scope

Koyun et al. (2026), *Slide Selection Introduces Sampling-Induced Prediction Uncertainty in Digital Pathology AI*, studied six MIL architectures, developed using TCGA-BRCA and evaluated on 122 CPTAC-BRCA patients with 400 WSIs. HER2 single-slide patient-level AUROC was 0.653–0.768; all-slide aggregation AUROC was 0.708–0.804 (architecture-controlled improvement 0.036–0.073). The recurrence-score endpoint was a research-derived RNA-seq surrogate, not a commercial assay. The study aggregated patch embeddings, not average slide probabilities. Its discussion suggests evaluating sequential slide addition; its oracle best/worst comparisons are retrospective and not deployable. See https://pmc.ncbi.nlm.nih.gov/articles/PMC13510440/ (Sections 2, 3.1, 4, 5).

The CEEDesigns.jl framework treats acquisition as a cost-aware MDP and uses historical case similarity for predictive transitions. Our Python prototype is a new discretized implementation of related ideas, not the package itself or an exact port of DistanceBased or DPW/MCTS. An unexecuted native API example is included separately. See https://merck.github.io/CEEDesigns.jl/stable/tutorials/SimpleGenerative.html and the upstream repository. The published drug-discovery case study (DOI 10.1007/978-3-032-37685-5_49) reports a pilot and a static glioma example with simulated histology; neither is validation of this pathology adaptation.

## 2. Data-generating mechanism

Each synthetic patient has a binary HER2-like label Y ~ Bernoulli(0.32). The prevalence is an arbitrary simulation assumption, not the paper's observed prevalence. A patient random effect B ~ N(0, 0.75²) induces slide dependence. Slide-specific latent quality q ~ Uniform(0.05,1); observable preview is clip(q + N(0,0.18²), 0,1). Rank is descending preview, which is known before costly processing. The slide score is (2Y−1) D(0.38+0.95q) + B + ε, where D is −1 with probability 0.12 (discordant sampling), otherwise +1; ε ~ N(0,[1.15+0.45(1−q)]²). Scores are discretized at −0.9, 0, 0.9. All parameters are illustrative, not estimated from real pathology. One unit of resource equals one full slide, excluding preview and planning costs.

Development: 3,200 synthetic patients (seed 101). Tuning: 1,200 (202). Main test: 122 (303), exactly 400 slides by imposing synthetic counts (24 two-slide, 58 three-slide, 22 four-slide, 18 five-slide patients). This matches only the aggregate sample sizes in the paper, not its actual distribution. Multi-slide historical development data are assumed for feasibility, not inferred from TCGA. Additional test scenarios: independent replicate seed 304; weaker signal (0.65 multiplier, 305); stronger shared patient noise (SD 1.5, 306); additive score shift +0.65 (307). No retuning in stress tests.

## 3. Mathematics

For each available slide count m, historical cases contribute complete joint vectors (Y, Z1,...,Zm), with ranks defined by cheap observable previews, not arbitrary slide identifiers. For four score bins, a normalized exponential channel K(a|b) proportional to exp(−2|a−b|) smooths each historical outcome coordinate. The joint law is the average of each historical label's product of channels, with negligible positive pseudocounts. Conditioning on revealed rank/bin pairs gives p(s)=P(Y=1|s) and P(Zj=b|s) from the same joint law. This preserves a coherent posterior and transition distribution and retains dependence through historical cases. Smoothing is not the upstream package's exact kernel.

Under squared loss, optimal posterior prediction p has conditional risk R(s)=p(1−p). For slide-count penalty λ, the finite-horizon Bellman recurrence is V(s)=min[R(s), min over unobserved j of {λ + sum_b P(Zj=b|s)V(s∪{j:b})}]. Terminal states use R(s). At the initial state stopping is disallowed. Depth-one planning is the greedy comparator; full remaining-depth planning uses exact recursion with caching, feasible here because at most five ranks and four bins produce at most 5^5 states. This solver is not MCTS and is not generally scalable to high-dimensional WSI features. All policies use the same probability model, isolating acquisition strategy rather than model architecture. Test labels are used only for evaluation, never to choose a slide. Unobserved scores are revealed only upon acquisition.

## 4. Evaluation

Baseline policies: random one and two slides; preview-ranked one and two slides; all slides; preview-ranked confidence stopping; greedy one-step acquisition. The primary permissive tuning rule selects minimum mean slides subject to tuning Brier ≤ all-slide Brier + 0.015. This tolerance is exploratory, not a clinically meaningful margin. After observing the initial run's collapse to one slide, a secondary exploratory rule was added: Brier ≤ all-slide + 0.005 and AUROC ≥ all-slide − 0.015, using tuning data only to select parameters. Because the first test results had already been inspected, this secondary analysis is **not confirmatory**, even though parameter selection uses tuning data only. A fresh test cohort is required for confirmatory work. The script retains both rules. Confidence threshold and cost penalties are enumerated in the script; selected values are in configuration.json. All-slide tuning Brier=0.16524 and AUROC=0.79969. No formal non-inferiority hypothesis test or power calculation is claimed. Sensitivity/specificity use a fixed 0.5 cutoff; this is not a clinical threshold.

## 5. Actual computed results

See README for the main table and results/metrics.csv for every scenario. The permissive policies all selected one slide per patient; they matched the best-preview single-slide comparator, with no incremental adaptive benefit. Under the stricter rule, lookahead λ=0.008 selected 1, 2, 3, 4 and 5 slides for 31, 55, 19, 9 and 8 patients respectively. It saved 126 slide units out of 400 (31.5%); mean paired difference −1.033 slides (95% percentile bootstrap interval −1.180 to −0.877). It stopped before all available slides in 68.0% of patients. Brier difference vs all slides +0.00848 (−0.00076, +0.01965); AUROC difference −0.03399 (−0.06536, −0.00288). Intervals use 1,000 paired patient bootstrap resamples, conditional on the trained policies and simulated test cohort, not simulation-level or training uncertainty. The stricter policy missed both its tuning guardrails on this test. At 0.5, sensitivity was 0.395 versus 0.500 for all slides. These results argue against clinical interpretation.

Example trace: test-00003 used all five available slides in order 3,2,4,1,5 and still had an incorrect molecular prediction; test-00005 used two of three slides, with p=0.769 and label 1. These are synthetic examples of adaptive actions, not clinical cases. Greedy and confidence policies are competitive; preview-ranked two slides had Brier 0.16213, AUROC 0.79574, and exactly two slide units. It dominates the stricter lookahead in this run. A second synthetic cohort gives lookahead AUROC 0.8163 vs full 0.8166, but Brier worsens from 0.1650 to 0.1694. Stress scenarios show variable direction and magnitude of effects. No operating point is asserted optimal in real data.

## 6. Limitations and interpretation

No actual slide embeddings or clinical labels, no MIL implementation, no benchmark of the native Julia package, no measured latency or dollars, and no external reproduction. Preview rank assumes cheaply measurable meaningful quality; some tumor fraction estimates require costly processing and cannot be used as free metadata. Score aggregation differs from the published embedding concatenation. Discretization and historical strata can lose information; conditional posterior estimates may be overconfident under shifts. Bootstrap intervals omit learning and scenario uncertainty. The study is exploratory, not an unbiased confirmatory test. It is a feasibility artifact that exposes where the method needs improvement. The synthetic slide savings should not be presented as actual cost reduction or external scientific adoption.

## 7. Next technical work

Obtain frozen model outputs and authorized preview features; verify genuinely multi-slide development cohorts; support variable slide-specific metadata and cost; implement a subset MIL inference callback; benchmark native CEEDesigns.jl against simple baselines; assess calibration and sensitivity with meaningful clinical endpoints; freeze protocol and thresholds before new evaluation. Independently run with Abbas and record both positive and negative results.

## References

1. Koyun OC et al. Cancers 2026;18(16):2540. https://doi.org/10.3390/cancers18162540
2. Bíma J et al. Cost-Aware Triage in Drug Discovery: A CEEDesigns.jl Case Study at MSD. ECML PKDD 2026 proceedings, pp. 431–435. https://doi.org/10.1007/978-3-032-37685-5_49
3. CEEDesigns.jl upstream source: https://github.com/Merck/CEEDesigns.jl and documentation https://merck.github.io/CEEDesigns.jl/stable/api.html
4. Bíma J et al. CEEDesigns.jl: Enabling Cost-Efficient Experimental Design. Supplied unpublished draft; not cited as accepted publication.

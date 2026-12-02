# Retrospective validation protocol: adaptive information acquisition in digital pathology

**Proposed research protocol — not approved or executed.**

## Objective and estimand

Determine whether patient-specific sequential acquisition can improve the trade-off between patient-level HER2 prediction reliability and computational resource consumption relative to fixed, exhaustive and adaptive baseline policies. This retrospective evaluation concerns processing existing digital slides, not physical specimen acquisition or diagnostic decisions.

The primary estimands are paired differences in patient-level Brier loss and total measured computational resources between policies. An operating point is acceptable only if prespecified predictive reliability requirements are met; resource savings alone are not sufficient. Define the performance margin, resource target and sample size with pathology and statistical experts before a confirmatory study.

## Data and governance

Use authorized, pseudonymous patient and slide identifiers, reference HER2 labels, cohort/fold, pre-acquisition metadata, frozen slide predictions or patch embeddings, patch counts, measured processing times and a frozen subset-inference pipeline. Document data provenance, authorization and permitted uses. No identifying data or unapproved uploads. Obtain applicable institutional and regulatory approvals before data transfer or analysis.

Separate development, tuning and final evaluation at the patient level. Verify that historical development contains sufficient multi-slide cases to estimate conditional transitions. Do not tune on an independent published evaluation cohort and subsequently call it external validation. If an independent cohort is unavailable, use nested patient-level cross-validation and label it internal evaluation. Freeze acquisition rules, model calibration and thresholds before opening an untouched test set.

## Intervention and comparators

Use the same frozen predictor and eligible slide pool across policies. Compare random single/two-slide acquisition (fixed seeds), preview-ranked one/two slides, full aggregation, confidence stopping, greedy information acquisition and multi-step planning. Include a native CEEDesigns.jl policy when its implementation has been tested. Document its version and differences from the finite-state Python solver. If only slide scores are available, label that benchmark as score-level feasibility; do not claim it reproduces patch-embedding aggregation.

Audit whether each feature is available before acquisition. Do not use latent slide quality, withheld predictions, test labels or post-processing metadata when making decisions. If slide identity is not comparable across patients, first evaluate fixed-order adaptive stopping or use a validated permutation-invariant candidate representation.

## Outcomes and analysis

- Primary: paired Brier loss and measured computational resource consumption (preview, feature extraction, aggregation and planning overhead included).
- Secondary: AUROC, sensitivity and specificity at prespecified cutoffs, calibration, acquisition count, early stopping, incorrect early stopping, abstention, and distribution-shift behavior.
- Quantify trade-offs across a prespecified range of costs and uncertainty tolerances; compare policies at matched resource or performance budgets when feasible.
- Use paired patient bootstrap intervals; account for learning variability where feasible. Prespecify subgroup analyses, missing-data handling and multiplicity treatment. Do not interpret exploratory thresholds as clinical margins or infer non-inferiority from nonsignificant differences.
- Report failure to meet safety or prediction requirements and negative findings, not only favorable operating points.

## Reproducibility and independent review

Archive the protocol, data dictionary, frozen model versions, code revision, seeds, operating points, logs, patient-level outputs where permitted, aggregated results and limitations. Independent reproduction should record the dataset and version, execution steps, observed findings and discrepancies. Publish only materials permitted for dissemination. The goal is verifiable methodological evaluation, not a predetermined positive result.

## Feasibility checklist

1. Establish historical multi-slide availability and subset-level inference capability.
2. Identify genuinely inexpensive preview features, their availability and acquisition costs.
3. Test the pipeline on a permitted 10–20-patient integration sample; do not use this sample for performance conclusions.
4. Determine the target endpoint, cost model, performance requirements and statistical design.
5. Run a fully specified benchmark on appropriate separate cohorts; record all outcomes.

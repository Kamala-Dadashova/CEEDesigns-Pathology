# Proposed external evaluation with Dr. Abbas Alili

**For scientific discussion only — not agreed, approved, or executed by Wake Forest.**

Question: Can an adaptive sequential acquisition policy preserve useful patient-level HER2 discrimination and probability accuracy while reducing expensive WSI processing relative to clinically realistic alternatives?

1. Confirm what is acquired: existing digital WSI analysis, not physical slide creation, staining, or clinical diagnostic testing. Identify available metadata before expensive feature extraction, measured cost per slide, and preview overhead. If meaningful slide identity is unavailable, investigate adaptive stopping with a fixed order first.
2. Ask for pseudonymous patient and slide IDs, patient-level HER2 reference, cohort/fold, available pre-acquisition metadata, frozen slide predictions or patch embeddings, patch count/compute time, and code to run the existing trained MIL model on an arbitrary subset. No identifying data or unapproved uploads. Obtain institutional, employer and work-authorization clearance as needed.
3. Preserve patient-wise separation. TCGA-BRCA may not provide enough repeated slides for development; do not reuse the published independent CPTAC test for tuning and then call it external validation. Identify a separate historical multi-slide dataset or use nested patient-wise cross-validation explicitly labeled as internal evaluation. Freeze all acquisition, calibration and threshold rules before an untouched independent cohort.
4. Baselines: random single slide averaged over fixed seeds, preview-ranked single and two slides, full aggregation, confidence stopping, greedy cost-aware selection, native CEEDesigns.jl planner. No label-conditioned oracle for deployment. For architecture-controlled comparison use the same frozen MIL architecture and subset inference for each policy, or clearly separate a score-only feasibility benchmark.
5. Primary endpoints: paired patient-level Brier and total measured computational resource; secondary AUROC, sensitivity/specificity at a predeclared cutoff, calibration, failure/abstention, subgroup and domain-shift behavior. Include feature extraction, preview, aggregation and planner latency. Determine clinically justified margins, safety constraints and sample size with domain experts before confirmatory evaluation. Use paired patient bootstrap, and report uncertainty due to training where feasible. No clinical decisions in this retrospective study.
6. Deliverables: dated approved protocol, versioned code/data access records, reproducible results and limitations, independent run or review by Abbas (who did what, what dataset, what findings), and public dissemination only with approvals. If findings are negative, report them. A letter should describe verified facts and distinguish the mathematical component from the entire drug-discovery endeavor.

## First meeting decisions

- Is there enough historical multi-slide material for learning the conditional joint model? Can we acquire subset-level frozen inference?
- Which quality features exist before expensive WSI inference? Which are only available afterward?
- Which endpoint and cost measure matter to the actual workflow? Who will independently execute the code?
- Agree on feasibility and governance, not a promised positive result or endorsement.

## Minimum initial data request

A small permitted example of 10–20 multi-slide patients (for schema and pipeline integration only, not performance conclusions) and a description of the development/evaluation populations. Follow with sufficient separate multi-slide development, tuning and evaluation cohorts.

# Methodological perspective: the value of sequential information acquisition

## A general decision problem

Many biomedical workflows acquire evidence incrementally. A predictor estimates a target property given observed evidence, whereas an acquisition policy determines which information to obtain. The latter problem becomes important when observations are expensive, uncertain, redundant, complementary, or have variable value across cases. Cost-aware experimental design provides a common abstraction linking a predictive model to explicit acquisition and stopping decisions.

The finite-state prototype uses a coherent fitted joint distribution to compute posterior risk and conditional future observations. Under that model and the specified finite horizon, the Bellman solution minimizes expected terminal Brier risk plus acquisition penalty over the available policies. This is a model-relative optimality statement: it is not a guarantee of superiority on held-out data, under misspecification, or once planning overhead is included.

## Why lookahead can matter: an analytical illustration

Consider a deliberately abstract example, unrelated to actual pathology biology. Let three independent fair binary observations $X_1,X_2,X_3$ determine a target $Y=X_1\oplus X_2\oplus X_3$ (parity). Suppose $X_1$ is already observed, each remaining observation costs $\lambda=0.04$ in Brier-risk units, and terminal predictions use the true conditional probability.

| Policy from the current state | Remaining acquisitions | Expected terminal Brier risk | Total objective |
|---|---:|---:|---:|
| Stop now | 0 | 0.25 | 0.25 |
| Acquire exactly one additional observation | 1 | 0.25 | 0.29 |
| Acquire both remaining observations | 2 | 0.00 | 0.08 |

A one-step rule stops because either additional observation alone yields zero expected risk reduction. A two-step planner recognizes that the pair resolves uncertainty and selects both. The exact expected objective is lower by 0.17 relative to stopping. This is a mathematical counterexample to the general optimality of greedy stopping, not a claim that biological slides follow a parity relationship, or that this example was run through either package.

More generally, the expected one-step Brier-risk reduction for an action $j$ is

$$
R(s)-\mathbb{E}[R(s')\mid s,j]=\operatorname{Var}(p(s')\mid s,j).
$$

This follows from the law of total variance under the same coherent conditional model. One-step value can be small even when a sequence of measurements has substantial joint value. Conversely, in highly redundant or weakly informative settings, simple policies may perform as well as or better than a learned multi-step policy in finite-sample evaluation.

## Practical comparison and applicability

- **Decision quality:** an acquisition policy targets expected future predictive risk rather than a fixed quantity of data; reliable conditional modeling and calibration are prerequisites.
- **Resource efficiency:** acquisition cost is explicit in the objective; a deployment-level comparison must include preview, inference and planning overhead, not just observation counts.
- **Adaptivity:** individual cases can receive different amounts of evidence; evaluation must examine premature stopping and failure cases, including subgroup and distribution-shift behavior.
- **Transparency:** policy traces and cost–performance curves make acquisition decisions inspectable and permit comparison against simpler alternatives.
- **Generalization:** the same state/action/target/cost abstraction can describe assays, images or molecular measurements, provided the observation model, action definitions and validation are appropriate for each domain.

The synthetic pathology benchmark demonstrates adaptivity but does not show superiority over preview-ranked acquisition. This distinction motivates a more focused research program: identify settings with genuine information complementarity, model conditional outcomes more accurately, and assess whether planning overhead is justified by empirically measured performance and resource gains.

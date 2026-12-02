# Native CEEDesigns.jl integration (unexecuted)

The Python benchmark does not call Julia. Julia is unavailable in the preparation environment and outbound Git access was blocked. The scaffold follows the documented generative-design API and is intended for review and execution against a pinned upstream revision on a machine with Julia. It is a model-generated demonstration, not a held-out benchmark. It assumes an initial slide is already observed, uses three-slide historical cases, and does not expose target acquisition as an action. The native entropy and continuous-score configuration is different from the executed Python Brier objective. Verify API compatibility and scientific types with the selected package version; archive Project.toml/Manifest.toml and upstream commit before reporting native results.

```bash
julia julia/setup.jl
julia --project=julia julia/native_demo.jl
```

API: https://merck.github.io/CEEDesigns.jl/stable/api.html ; tutorial: https://merck.github.io/CEEDesigns.jl/stable/tutorials/SimpleGenerative.html. The scaffold must be tested before external claims.

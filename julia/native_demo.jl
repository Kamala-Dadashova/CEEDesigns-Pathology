# UNEXECUTED integration scaffold. Uses documented CEEDesigns.jl API.
# It evaluates model-generated trajectories, not the held-out Python benchmark.
using CEEDesigns, CEEDesigns.GenerativeDesigns
using CSV, DataFrames, ScientificTypes, Random
Random.seed!(101)
source = CSV.read(joinpath(@__DIR__, "..", "data", "development.csv"), DataFrame)
# Separate patient strata preserve comparable preview-ranked acquisitions.
rows = filter(r -> r.n_slides == 3, source)
data = unstack(select(rows, :patient_id, :label, :rank, :slide_score), [:patient_id,:label], :rank, :slide_score; renamecols = x -> "rank" * string(x))
select!(data, Not(:patient_id))
data = coerce(data, Dict(:label => Multiclass, :rank1 => Continuous, :rank2 => Continuous, :rank3 => Continuous))
(; sampler, uncertainty, weights) = DistanceBased(data; target="label", uncertainty=Entropy(), similarity=Exponential(; λ=0.5))
# No target-label acquisition action. First slide already observed (example value).
costs = Dict("slide$i" => ((1,1) => ["rank$i"]) for i in 2:3)
evidence = Evidence("rank1" => 0.3)
solver = GenerativeDesigns.DPWSolver(; n_iterations=2000, tree_in_info=true)
designs = efficient_designs(costs; sampler, uncertainty, thresholds=6, evidence, solver, repetitions=10, mdp_options=(;max_parallel=1, discount=1.0, costs_tradeoff=(1.0,0.0)))
show(stdout, MIME("text/plain"), designs)
println()

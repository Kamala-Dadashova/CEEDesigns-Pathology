using Pkg
Pkg.activate(@__DIR__)
Pkg.add(url="https://github.com/Merck/CEEDesigns.jl")
Pkg.add(["CSV", "DataFrames", "ScientificTypes"])
Pkg.status()

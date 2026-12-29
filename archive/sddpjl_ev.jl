# Uavhengig kontroll av vaar egen SDDP: SAMME Sira-Kvina-ukemodell (eksportert av sddpjl_ev.py) loest med SDDP.jl og HiGHS.
# Kvadratiske kostnader er tangentplan (ytre tilnaerming, saa grensen blir litt for hoey). julia --project=julia sddpjl_ev.jl modell.json iterasjoner,.. ut.json
using SDDP, JuMP, HiGHS, JSON, Printf, Random
m = JSON.parsefile(ARGS[1]); blokker = parse.(Int, split(ARGS[2], ",")); ut = ARGS[3]
n, K, W, E = m["n"], m["K"], m["weeks"], m["E"]; D, δ, γ = Float64(m["D"]), Float64(m["delta"]), Float64(m["gamma"])
C, ub, ε, εb, hk = (Float64.(m[k]) for k in ("C", "ubar", "eps", "epsb", "hk")); up = Int.(m["up"]); p0 = Float64.(m["p0"])
g = SDDP.Graph((0, 0))
for w in 1:W, k in 1:K; SDDP.add_node(g, (w, k)); end
for k in 1:K; SDDP.add_edge(g, (0, 0) => (1, k), p0[k]); end
for w in 1:W, k in 1:K, j in 1:K; SDDP.add_edge(g, (w, k) => (w == W ? 1 : w + 1, j), δ * Float64(m["P"][k][j])); end
opt = optimizer_with_attributes(HiGHS.Optimizer, "output_flag" => false, "threads" => 1)
Umax = sum(hk .* ub); smax = 4.0 * maximum(ub)
model = SDDP.PolicyGraph(g; sense = :Max, upper_bound = 40.0, optimizer = opt) do sp, node
    w, k = node
    @variable(sp, 0 <= S[1:n] <= 1, SDDP.State, initial_value = 0.5)
    @variable(sp, 0 <= u[i = 1:n] <= ub[i]); @variable(sp, b[1:n] >= 0); @variable(sp, cU); @variable(sp, cu[1:n]); @variable(sp, cb[1:n])
    U = @expression(sp, sum(hk[i] * u[i] for i in 1:n))
    @constraint(sp, bal[i = 1:n], S[i].out - S[i].in + D / C[i] * (u[i] + b[i] - (up[i] > 0 ? u[up[i]] + b[up[i]] : 0.0)) == 0)
    for v in range(0, Umax, length = 61); @constraint(sp, cU >= γ * v * U - 0.5 * γ * v^2); end
    for i in 1:n
        for v in range(0, ub[i], length = 31); @constraint(sp, cu[i] >= ε[i] * v * u[i] - 0.5 * ε[i] * v^2); end
        for v in smax .* range(0, 1, length = 25) .^ 2; @constraint(sp, cb[i] >= εb[i] * v * b[i] - 0.5 * εb[i] * v^2); end
    end
    @stageobjective(sp, D * (Float64(m["price"][w][k]) * U - cU - sum(cu) - sum(cb)))
    SDDP.parameterize(sp, 1:E) do e
        for i in 1:n; JuMP.set_normalized_rhs(bal[i], Float64(m["q"][w][i]) * D * Float64(m["qf"][w][k][e]) / C[i]); end
    end
end
Random.seed!(1); t0 = time(); gjort = 0
for bl in blokker
    global gjort
    SDDP.train(model; iteration_limit = bl - gjort, print_level = 0, add_to_existing_cuts = gjort > 0, sampling_scheme = SDDP.InSampleMonteCarlo(max_depth = 156, terminate_on_dummy_leaf = false))
    gjort = bl; nodes = Any[]
    for w in 1:W, k in 1:K
        a = Float64[]; B = Vector{Float64}[]
        for c in model[(w, k)].bellman_function.global_theta.cuts
            c.constraint_ref === nothing && continue
            push!(a, c.intercept); push!(B, [get(c.coefficients, Symbol("S[$i]"), 0.0) for i in 1:n])
        end
        push!(nodes, Dict("w" => w - 1, "m" => k - 1, "a" => a, "b" => B))
    end
    bd = SDDP.calculate_bound(model); open(io -> write(io, JSON.json(Dict("model" => "ev", "iterations" => gjort, "seconds" => time() - t0, "bound" => bd, "niv" => m["niv"], "xg" => m["xg"], "nodes" => nodes))), ut, "w")
    @printf("SDDP.jl %d iterasjoner, grense %.4f, %.0f s\n", gjort, bd, time() - t0); flush(stdout)
end

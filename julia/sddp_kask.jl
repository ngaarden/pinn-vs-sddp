# Independent SDDP baseline: SDDP.jl on the weekly model exported by `python -m floquet.sddpjl export`.
#
#   julia --project=julia julia/sddp_jl.jl model_head_n4_K5_E8 --iters 25,50,100,200,400 [--depth 104] [--tangents 41,21]
#   julia --project=julia julia/sddp_jl.jl model_head_n4_K5_E8 --check      # derivative check of the cuts
#   ... --no-cut-deletion     keep every cut (SDDP.jl's cut selection off); output names get "_nocut" before --suffix
#
# Infinite-horizon (cyclic) Markovian policy graph: nodes (week w, price state m); edges (w, m) -> (w + 1, m') with
# probability delta P[m, m'], so the weekly discount enters as the probability of continuing (SDDP.jl's
# infinite-horizon formulation). Stage problem at node (w, m), given the incoming storage S_in:
#
#   max  D (eta P_{w,m} U - cU - sum_i c_i) + theta,   cU ~ gamma/2 U^2,  c_i ~ eps_i/2 u_i^2
#   U = sum_i h_i u_i,  h_i = 1 + beta_i (S_in_i - 1/2)                (head frozen at the start of the week)
#   S_out_i = S_in_i - D/C_i (u_i + spill_i) + max(inflow_i / C_i, -S_in_i),   0 <= u_i <= ubar_i,  spill_i >= 0,
#   0 <= S_out_i <= 1,  inflow_i = q_i(w) D + nu_i sqrt(D) z_i sqrt(4 S_in_i (1 - S_in_i)),
#
# with z one of the E inflow scenarios of week w (independent across reservoirs, or the common +-1 shocks of our
# own SDDP). The quadratic costs are represented by tangent planes (cU >= tangents of gamma/2 U^2, c_i >= tangents
# of eps_i/2 u_i^2), so every stage problem is an LP for HiGHS's simplex: --tangents 41,21 (default; error below
# 0.1 % of the annual reward) or --tangents 12,6 (exactly those of floquet/sddp.py, for the replica). HiGHS's QP
# solver failed numerically on some stage problems, hence LPs. With a head effect the cut slope gets the envelope
# term D (eta P - gamma U) beta_i u_i, the derivative of the frozen head, exactly as in floquet/sddp.py; without a
# head effect the cuts are SDDP.jl's own.

using SDDP, JuMP, HiGHS, JSON, Printf, Random

const ROOT = dirname(@__DIR__)
const RESULTS = joinpath(ROOT, "results", "sddpjl")

# ----- cut slopes with the envelope term of the frozen head --------------------------------------------------
struct HeadEnvelope <: SDDP.AbstractDualityHandler end

function SDDP.get_dual_solution(node::SDDP.Node, ::HeadEnvelope)
    obj, λ = SDDP.get_dual_solution(node, SDDP.ContinuousConicDuality())
    sp = node.subproblem
    h = sp.ext[:hydro]
    if any(!iszero, h.beta)
        g = h.D * (h.eta * h.price - h.gamma * JuMP.value(sp[:U]))
        u = sp[:u]
        for i in eachindex(h.beta)
            λ[Symbol("S[$i]")] += g * h.beta[i] * JuMP.value(u[i])
        end
    end
    return obj, λ
end

SDDP.prepare_backward_pass(::SDDP.Node, ::HeadEnvelope, ::SDDP.Options) = () -> nothing
SDDP.duality_log_key(::HeadEnvelope) = "E"

# ----- the model -------------------------------------------------------------------------------------------
function build(m; tangents = (41, 21))
    n, K, W, E = m["n"], m["K"], m["weeks"], m["E"]
    D, δ, η, γ = Float64(m["D"]), Float64(m["delta"]), Float64(m["eta"]), Float64(m["gamma"])
    C, ubar, ε, ν, β = (Float64.(m[k]) for k in ("C", "ubar", "eps", "nu", "beta"))
    q = [Float64.(m["q"][w]) for w in 1:W]
    price = [Float64.(m["price"][w]) for w in 1:W]
    P = [Float64(m["P"][a][b]) for a in 1:K, b in 1:K]
    p0 = Float64.(m["p0"])
    Z = [[Float64.(m["noise_scenarios"][w][e]) for e in 1:E] for w in 1:W]
    hmax = Float64(m["hmax"])
    up = haskey(m, "up") ? Int.(m["up"]) : zeros(Int, n)
    graph = SDDP.Graph((0, 0))
    for w in 1:W, k in 1:K
        SDDP.add_node(graph, (w, k))
    end
    for k in 1:K
        SDDP.add_edge(graph, (0, 0) => (1, k), p0[k])
    end
    for w in 1:W, k in 1:K, k2 in 1:K
        SDDP.add_edge(graph, (w, k) => (w == W ? 1 : w + 1, k2), δ * P[k, k2])
    end
    optimizer = JuMP.optimizer_with_attributes(HiGHS.Optimizer, "output_flag" => false, "threads" => 1)
    return SDDP.PolicyGraph(graph; sense = :Max, upper_bound = Float64(m["upper_bound"]),
                            optimizer = optimizer) do sp, node
        w, k = node
        @variable(sp, 0 <= S[1:n] <= 1, SDDP.State, initial_value = 0.5)
        @variable(sp, 0 <= u[i = 1:n] <= ubar[i])
        @variable(sp, spill[1:n] >= 0)
        @variable(sp, U)
        @constraint(sp, energy, U - sum(u) == 0)                 # coefficients become -h_i(S_in) below
        # cascade: release and spill of the reservoir above (up[i], 0 = none) flow into reservoir i
        @constraint(sp, balance[i = 1:n], S[i].out - S[i].in + D / C[i] * (u[i] + spill[i]) -
                    (up[i] > 0 ? D / C[i] * (u[up[i]] + spill[up[i]]) : 0.0) == 0)
        Pw = price[w][k]
        sp.ext[:hydro] = (price = Pw, beta = β, D = D, eta = η, gamma = γ)
        @variable(sp, cU)                                         # tangent planes of the quadratic costs
        @variable(sp, ci[1:n])
        for Uk in range(0, sum(ubar), length = tangents[1]) .* hmax
            @constraint(sp, γ * Uk * U - cU <= 0.5 * γ * Uk^2)
        end
        for i in 1:n, uk in range(0, ubar[i], length = tangents[2])
            @constraint(sp, ε[i] * uk * u[i] - ci[i] <= 0.5 * ε[i] * uk^2)
        end
        @stageobjective(sp, D * (η * Pw * U - cU - sum(ci)))
        SDDP.parameterize(sp, 1:E) do e
            for i in 1:n
                # SDDP.jl fixes the incoming state before parameterize (its stability report does not)
                s = JuMP.is_fixed(S[i].in) ? JuMP.fix_value(S[i].in) : 0.5
                JuMP.set_normalized_coefficient(energy, u[i], -(1 + β[i] * (s - 0.5)))
                infl = q[w][i] * D + ν[i] * sqrt(D) * Z[w][e][i] * sqrt(max(4 * s * (1 - s), 0.0))
                JuMP.set_normalized_rhs(balance[i], max(infl / C[i], -s))
            end
        end
    end
end

# ----- output --------------------------------------------------------------------------------------------------
function export_cuts(model, path, m, iters, seconds)
    n, K, W = m["n"], m["K"], m["weeks"]
    nodes = Any[]
    total = 0
    for w in 1:W, k in 1:K
        a = Float64[]
        b = Vector{Float64}[]
        for c in model[(w, k)].bellman_function.global_theta.cuts
            c.constraint_ref === nothing && continue              # removed by SDDP.jl's cut selection
            push!(a, c.intercept)
            push!(b, [get(c.coefficients, Symbol("S[$i]"), 0.0) for i in 1:n])
        end
        total += length(a)
        push!(nodes, Dict("w" => w - 1, "m" => k - 1, "a" => a, "b" => b))
    end
    bound = SDDP.calculate_bound(model)
    rec = Dict("model" => m["name"], "iterations" => iters, "seconds" => seconds, "bound" => bound,
               "cuts_per_node" => total / (W * K), "nodes" => nodes)
    open(io -> write(io, JSON.json(rec)), path, "w")
    return bound, total / (W * K)
end

function fd_check(model, m; node_index = (20, 3), h = 1e-5)
    n = m["n"]
    node = model[node_index]
    s0 = Dict(Symbol("S[$i]") => 0.5 for i in 1:n)              # at S = 1/2 the noise scale has zero slope
    path = Tuple{Tuple{Int,Int},Int}[]
    worst = 0.0
    for e in 1:min(2, m["E"])
        r0 = SDDP.solve_subproblem(model, node, s0, e, path; duality_handler = HeadEnvelope())
        for i in 1:n
            sp_ = copy(s0); sp_[Symbol("S[$i]")] += h
            sm_ = copy(s0); sm_[Symbol("S[$i]")] -= h
            rp = SDDP.solve_subproblem(model, node, sp_, e, path; duality_handler = nothing)
            rm = SDDP.solve_subproblem(model, node, sm_, e, path; duality_handler = nothing)
            fd = (rp.objective - rm.objective) / (2h)
            d = r0.duals[Symbol("S[$i]")]
            worst = max(worst, abs(d - fd) / max(abs(fd), 1e-3))
            @printf("  node %s, scenario %d, reservoir %d: cut slope %+.6f   finite difference %+.6f\n",
                    string(node_index), e, i, d, fd)
        end
    end
    @printf("  largest relative difference %.2e\n", worst)
    return worst
end

function main(args)
    name = args[1]
    blocks = [25, 50, 100, 200, 400]
    depth, tangents, check, seed, suffix = 104, (41, 21), false, 1, ""
    nocut = false                                              # --no-cut-deletion (docs/ARCH_SWEEP.md, stage 0)
    i = 2
    while i <= length(args)
        a = args[i]
        if a == "--iters"
            blocks = parse.(Int, split(args[i+1], ",")); i += 1
        elseif a == "--depth"
            depth = parse(Int, args[i+1]); i += 1
        elseif a == "--seed"
            seed = parse(Int, args[i+1]); i += 1
        elseif a == "--suffix"                                 # e.g. _long: output names <model><suffix>_it<k>
            suffix = args[i+1]; i += 1
        elseif a == "--tangents"
            tangents = Tuple(parse.(Int, split(args[i+1], ","))); i += 1
        elseif a == "--check"
            check = true
        elseif a == "--no-cut-deletion"                        # keep every cut: SDDP.jl's cut_deletion_minimum < 0
            nocut = true
        else
            error("unknown argument $a")
        end
        i += 1
    end
    m = JSON.parsefile(joinpath(ROOT, "julia", "models", name * ".json"))
    tag = name * (tangents == (41, 21) ? "" : "_t$(tangents[1])x$(tangents[2])") * (nocut ? "_nocut" : "") * suffix
    # without the flag SDDP.train gets exactly the arguments it got before (SDDP.jl's default cut_deletion_minimum = 1)
    cutkw = nocut ? (cut_deletion_minimum = -1,) : NamedTuple()
    mkpath(RESULTS)
    Random.seed!(seed)
    t0 = time()
    model = build(m; tangents = tangents)
    @printf("built %s (%d reservoirs, %d price states, %d inflow scenarios, %d+%d tangent planes) in %.1fs\n",
            name, m["n"], m["K"], m["E"], tangents[1], tangents[2], time() - t0)
    flush(stdout)
    if check
        SDDP.train(model; iteration_limit = 5, duality_handler = HeadEnvelope(), print_level = 0,
                   sampling_scheme = SDDP.InSampleMonteCarlo(max_depth = depth, terminate_on_dummy_leaf = false))
        fd_check(model, m)
        return
    end
    done = 0
    for blk in blocks
        SDDP.train(model; iteration_limit = blk - done, duality_handler = HeadEnvelope(),
                   sampling_scheme = SDDP.InSampleMonteCarlo(max_depth = depth, terminate_on_dummy_leaf = false),
                   add_to_existing_cuts = done > 0, print_level = 1, log_frequency = 25,
                   log_file = joinpath(RESULTS, tag * ".sddp.log"), cutkw...)
        done = blk
        bound, cpn = export_cuts(model, joinpath(RESULTS, @sprintf("%s_it%d.json", tag, done)), m, done, time() - t0)
        @printf("SDDP.jl %s: %d iterations, bound %.4f, %.0f cuts per node  [%.0fs]\n", tag, done, bound, cpn,
                time() - t0)
        flush(stdout)
    end
end

main(ARGS)

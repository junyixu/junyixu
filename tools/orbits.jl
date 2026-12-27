#!/usr/bin/env julia
#=
Full orbits for the README banner, integrated with ParticleTracer.jl.

The pusher is ParticleTracer's relativistic volume-preserving `RVPA_Cay3D`. The field is a
Solov'ev equilibrium, an exact solution of the Grad-Shafranov equation:

    psi(R, Z) = B0 kappa / (2 Rax^2 q0) * (R^2 Z^2 / kappa^2 + (R^2 - Rax^2)^2 / 4)
    B_R = -(1/R) dpsi/dZ,   B_Z = (1/R) dpsi/dR,   B_phi = B0 Rax / R

Its flux surfaces have the closed form used by make_banner.py:

    R = sqrt(Rax^2 + s cos t),   Z = kappa s sin t / (2 R)

In general an orbit does not close in the poloidal plane, because the gyrophase differs after
one poloidal transit. The initial pitch is therefore tuned by bisection until it does: an orbit
that starts on the midplane with p_R = 0 is periodic if p_R = 0 again when the guiding centre
crosses the midplane on the other leg (up-down symmetry plus time reversal).

    git clone https://github.com/junyixu/ParticleTracer.jl
    rm ParticleTracer.jl/Manifest.toml  # written by Julia 1.10; needed on 1.12
    julia --project=ParticleTracer.jl -e 'using Pkg; Pkg.instantiate()'
    julia --project=ParticleTracer.jl tools/orbits.jl tools/orbits.json
=#

using ParticleTracer
using LinearAlgebra: norm, dot, cross
using Printf: @printf, @sprintf

const PT = ParticleTracer
const Unit = PT.Constants.Unit
const E_CHARGE = PT.Constants.e
const M_E = PT.Constants.m_e
const M_D = 3.3435837768e-27  # deuteron mass (kg), CODATA 2018

# Equilibrium: a spherical tokamak, aspect ratio 1.8.
const RAX = 1.0     # magnetic axis (m)
const B0 = 1.0      # toroidal field on axis (T)
const Q0 = 1.05     # safety factor on axis
const KAPPA = 1.45  # elongation
const SMAX = 0.85   # boundary flux label s (m^2)

const C = B0 * KAPPA / (2 * RAX^2 * Q0)

psi(R, Z) = C * (R^2 * Z^2 / KAPPA^2 + (R^2 - RAX^2)^2 / 4)
flux_label(R, Z) = 2 * sqrt(psi(R, Z) / C)

"""Magnetic field (T) at a Cartesian position (m)."""
function field(x, y, z)
    R = hypot(x, y)
    BR = -C * 2R * z / KAPPA^2
    BZ = C * (2z^2 / KAPPA^2 + R^2 - RAX^2)
    Bphi = RAX * B0 / R
    c, s = x / R, y / R
    return [BR * c - Bphi * s, BR * s + Bphi * c, BZ]
end

"""ParticleTracer reads its time step from `UserInputs`; change it there."""
set_dt!(dt) = Core.eval(PT.Pushers.UserInputs, :(Δt = $dt))

struct Species
    mass::Float64
    sign::Int  # the pusher has q = +1, so the sign of the charge goes into the field
end

"""
Integrate from the outboard midplane at `R0` (m) with total momentum `p` (mc), p_R = 0 and
pitch `lam` = p_par / p (relative to B) until the guiding centre has crossed the midplane `ncross` times.
Returns positions (R, Z) in m, times, the midplane p_R / p at the last crossing, and the
relative drift of the canonical toroidal momentum and of |p|, and the range of p_par / p.
"""
function trace(sp::Species, R0, p, lam, ncross; steps_per_gyro = 600)
    u = Unit(B0, E_CHARGE, sp.mass)
    gam = sqrt(1 + p^2)
    dt = 2pi * gam / steps_per_gyro
    set_dt!(dt)
    push = PT.Pushers.RVPA_Cay3D
    b(x) = sp.sign .* field((x .* u.x)...) ./ u.B
    noE = zeros(3)

    x = [R0 / u.x, 0.0, 0.0]
    bhat = field(R0, 0.0, 0.0) |> B -> B ./ norm(B)  # no R component on the midplane
    P = p .* (lam .* bhat .+ sqrt(1 - lam^2) .* cross([1.0, 0.0, 0.0], bhat))
    x .-= P ./ gam .* (dt / 2)  # x and p are staggered by half a step

    # canonical toroidal momentum, normalised by m c * 1 m
    pphi(x, P) = begin
        xm = x .* u.x
        R = hypot(xm[1], xm[2])
        (xm[1] * P[2] - xm[2] * P[1]) + sp.sign * psi(R, xm[3]) / (u.B * u.x)
    end
    function gc_z(x, P)
        B = b(x)
        return (x .+ cross(P, B) ./ dot(B, B))[3]
    end
    pR(x, P) = (x[1] * P[1] + x[2] * P[2]) / hypot(x[1], x[2]) / p

    RZ = Tuple{Float64,Float64}[]
    ts = Float64[]
    ppar = (Inf, -Inf)
    pphi0, drift = NaN, 0.0
    zold, pRold, crossings, n = NaN, NaN, 0, 0
    armed = false  # skip the crossing at the start
    while true
        xn, Pn = push(x, P, noE, b(x))
        xmid = (x .+ xn) ./ 2  # position at the time of Pn
        n += 1
        R, Z = hypot(xmid[1], xmid[2]) * u.x, xmid[3] * u.x
        push!(RZ, (R, Z))
        push!(ts, (n - 1) * dt)
        flux_label(R, Z) < 1.1 * SMAX || return (; RZ, ts, res = NaN, drift, dp = NaN, ppar)
        h = pphi(xmid, Pn)
        isnan(pphi0) && (pphi0 = h)
        drift = max(drift, abs(h - pphi0))
        z, r = gc_z(xmid, Pn), pR(xmid, Pn)
        Bm = field((xmid .* u.x)...)
        ppar = (min(ppar[1], dot(Pn, Bm) / norm(Bm) / p), max(ppar[2], dot(Pn, Bm) / norm(Bm) / p))
        if armed && z * zold <= 0
            crossings += 1
            if crossings == ncross
                w = zold / (zold - z)
                # end exactly on the crossing
                a, bb = RZ[end-1], RZ[end]
                RZ[end] = (a[1] + w * (bb[1] - a[1]), a[2] + w * (bb[2] - a[2]))
                ts[end] = ts[end-1] + w * dt
                res = pRold + w * (r - pRold)
                return (; RZ, ts, res, drift = drift / p, dp = abs(norm(Pn) / p - 1), ppar)
            end
        end
        n > 5 && (armed = true)
        zold, pRold = z, r
        x, P = xn, Pn
        n < 5_000_000 || error("orbit does not come back to the midplane")
    end
end

"""Pitch closest to `lam` for which the orbit closes in the poloidal plane."""
function close_orbit(sp, R0, p, lam; width = 0.03, nscan = 121)
    f(l) = trace(sp, R0, p, l, 1).res
    ls = range(lam - width, lam + width; length = nscan)
    fs = f.(ls)
    ok(i) = isfinite(fs[i]) && isfinite(fs[i+1]) && fs[i] * fs[i+1] < 0 && abs(fs[i] - fs[i+1]) < 0.5
    cand = filter(ok, 1:nscan-1)
    isempty(cand) && error("no closed orbit near pitch $lam")
    i = argmin(j -> abs((ls[j] + ls[j+1]) / 2 - lam), cand)
    lo, hi, flo = ls[i], ls[i+1], fs[i]
    for _ in 1:45
        mid = (lo + hi) / 2
        fm = f(mid)
        fm * flo > 0 ? ((lo, flo) = (mid, fm)) : (hi = mid)
    end
    return (lo + hi) / 2
end

"""`n` points equally spaced in time over one closed orbit."""
function resample(RZ, ts, n)
    out = Vector{Tuple{Float64,Float64}}(undef, n)
    k = 1
    for i in 1:n
        t = ts[end] * (i - 1) / n
        while ts[k+1] < t
            k += 1
        end
        w = (t - ts[k]) / (ts[k+1] - ts[k])
        out[i] = RZ[k] .+ w .* (RZ[k+1] .- RZ[k])
    end
    return push!(out, out[1])
end

momentum(sp, keV) = (g = 1 + keV * 1e3 * E_CHARGE / (sp.mass * PT.Constants.c^2); sqrt(g^2 - 1))

const DEUTERON = Species(M_D, +1)
const ELECTRON = Species(M_E, -1)

# id, species, kinetic energy (keV), start on the outboard midplane (m), pitch p_par / p,
# samples per gyration in the SVG path
const RUNS = [
    ("ion", DEUTERON, 60.0, 1.26, 0.45, 16),
    ("pas", DEUTERON, 60.0, 1.30, 0.80, 16),
    ("ele", ELECTRON, 4600.0, 1.13, 0.70, 10),
]

function main(out)
    orbits = String[]
    for (id, sp, keV, R0, lam0, per_gyro) in RUNS
        p = momentum(sp, keV)
        lam = close_orbit(sp, R0, p, lam0)
        o = trace(sp, R0, p, lam, 2)
        gap = hypot((o.RZ[end] .- o.RZ[1])...)
        fine = trace(sp, R0, p, lam, 2; steps_per_gyro = 1200)
        n = 4000
        conv = maximum(hypot((a .- b)...) for (a, b) in zip(resample(o.RZ, o.ts, n), resample(fine.RZ, fine.ts, n)))
        u = Unit(B0, E_CHARGE, sp.mass)
        gyr = o.ts[end] / (2pi * sqrt(1 + p^2))
        Rs, Zs = first.(o.RZ), last.(o.RZ)
        smax = maximum(flux_label.(Rs, Zs))
        @printf("%s: %.0f keV, p = %.4g mc, pitch %.8f, period %.3g us, ~%.1f gyrations\n", id, keV, p, lam, o.ts[end] * u.t * 1e6, gyr)
        @printf("    R %.3f..%.3f m, Z %.3f..%.3f m, max s/smax %.3f\n", extrema(Rs)..., extrema(Zs)..., smax / SMAX)
        @printf("    p_par / p in %.2f..%.2f: %s\n", o.ppar..., prod(o.ppar) < 0 ? "trapped (banana)" : "passing")
        @printf("    closure gap %.2e m, dt/2 changes the orbit by %.2e m, P_phi drift %.1e, |p| drift %.1e\n", gap, conv, o.drift, o.dp)
        pts = resample(o.RZ, o.ts, round(Int, gyr * per_gyro))
        body = join((@sprintf("[%.5f,%.5f]", q...) for q in pts), ",")
        push!(orbits, @sprintf("    \"%s\": {\"species\": \"%s\", \"keV\": %g, \"pitch\": %.8f, \"period_us\": %.5g, \"RZ\": [%s]}",
            id, sp.sign > 0 ? "deuteron" : "electron", keV, lam, o.ts[end] * u.t * 1e6, body))
    end
    open(out, "w") do io
        println(io, "{")
        println(io, @sprintf("  \"field\": {\"Rax\": %g, \"B0\": %g, \"q0\": %g, \"kappa\": %g, \"smax\": %g},", RAX, B0, Q0, KAPPA, SMAX))
        println(io, "  \"orbits\": {\n", join(orbits, ",\n"), "\n  }\n}")
    end
end

main(ARGS[1])

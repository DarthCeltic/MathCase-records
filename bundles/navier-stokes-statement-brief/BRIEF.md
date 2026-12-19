# Navier-Stokes: statement fidelity brief (18 December 2026)

**Nothing here was compiled or run.** I read text only: one Clay text file already on this machine, and single files from two public GitHub repositories through `gh api` (contents endpoint). No clone, no download, no Lean, no build. Everything below about "what Lean proves" is what the files and READMEs say, not something I checked by building.

## 0. Sources actually read

| What | Where / hash | Read |
|---|---|---|
| Clay problem text (Fefferman) | local extract of https://www.claymath.org/wp-content/uploads/2022/06/navierstokes.pdf | whole text. Greek letters and symbols were lost in extraction. |
| Alpoge-Buckmaster repo | `tristanbuckmaster/navier-stokes`, default branch `main`, commit `ad53419de079eb8f95f60313473374624a348546` (committed 2026-11-20T13:33:17Z; matches "last push 20 Nov") | `README.md`, `lean/README.md`, `lean/NOTICE`, `lean/lean-toolchain`, `lean/lakefile.toml`, `lean/lake-manifest.json` (Mathlib entry only), `lean/Challenge.lean`, `lean/comparator.json` |
| OpenAI repo | `openai/NavierStokesAndEuler`, `main`, commit `f9e8bc5b38b6e212696e8a30e3e91517af887bbd` (committed 2026-09-10T13:40:53Z; matches "pushed 10 Sep") | `LICENSE`, `README.md`, `lean-toolchain`, `lakefile.toml`, `lake-manifest.json` (Mathlib entry only), `formalization.yaml`, `ComparatorChallenges/NavierStokes.lean`, `.json`, `README.md`, `NavierStokes/ComparatorSolution.lean`, `NavierStokes.lean` |
| An earlier reading of the same repositories (not included here) | its section B2 | Rechecked: see section 5 for what held and what did not. |

Licences (read first):
- Alpoge-Buckmaster: **no LICENSE file** at the repository root or in `lean/`; GitHub reports no licence. `lean/NOTICE` is a prose description of contents, not a licence. So I **quote nothing** from it. Section 2 describes its statements in ordinary notation and cites declaration names.
- OpenAI: **Apache-2.0** (`LICENSE`, and `formalization.yaml`). I quote a few headline lines from `ComparatorChallenges/NavierStokes.lean` at commit `f9e8bc5b` (file header: "Copyright 2026 The Formal Conjectures Authors", modified by OpenAI, Apache-2.0).

## 1. The Clay statement (Fefferman), in plain notation

Terms: a **velocity field** u(x,t) is a vector in R^3 at each point x and time t. **Pressure** p(x,t) is a number. **Viscosity** nu > 0 is the fluid's "stickiness". **Force** f(x,t) is an outside push. **Smooth** means infinitely differentiable. **Divergence-free** means the fluid cannot be compressed. A **breakdown** means: for some starting data, no smooth global solution exists.

Equations (my notation; in the extract the symbols nu, Delta, infinity and the inequality signs were dropped, so the formulas below are **my reconstruction from the visible text and standard form**, marked R):
- (1) R: du_i/dt + sum_j u_j du_i/dx_j = nu * Laplacian(u_i) - dp/dx_i + f_i, for x in R^n, t >= 0. The text visibly says nu is "a positive coefficient (the viscosity)" and the Laplacian is the sum of second x-derivatives.
- (2) div u = sum_i du_i/dx_i = 0.
- (3) u(x,0) = u0(x), with u0 smooth and divergence-free.
- (4) R: every x-derivative of u0 is bounded by C(alpha,K) (1+|x|)^(-K), for every derivative order alpha and every K. (Fast decay.)
- (5) R: every mixed x- and t-derivative of f is bounded by C(alpha,m,K) (1+|x|+t)^(-K). (Fast decay in space and time.)
- (6) R: p and u are smooth on R^n x [0, infinity).
- (7) R: the integral of |u(x,t)|^2 over R^n is bounded by one constant C for all t >= 0. (Bounded energy.)
- Periodic version: (8) u0 and f have period 1 in each coordinate (errata: p too). (9) R: derivatives of f bounded by C(1+|t|)^(-K), no decay in x asked. (10) u(.,t) has period 1 for all t. (11) p and u smooth on R^n x [0, infinity). The errata at the end of the file also gives a corrected formula that is labelled "Eqn (10)" but looks like the weak-form equation (12); I do not rely on it.

The four statements (n = 3, nu > 0 given):
- (A) R^3, **f = 0**: for every smooth divergence-free u0 satisfying (4), a smooth solution of (1),(2),(3),(6),(7) exists for all t >= 0.
- (B) Torus, **f = 0**: for every smooth divergence-free periodic u0, a smooth periodic solution of (1),(2),(3),(10),(11) exists for all t >= 0.
- (C) R^3 breakdown: there exist smooth divergence-free u0 and a smooth f, satisfying (4) and (5), for which **no** solution (p,u) of (1),(2),(3),(6),(7) exists on R^3 x [0, infinity). The force may be nonzero.
- (D) Torus breakdown: there exist smooth divergence-free u0 and smooth f satisfying (8),(9), for which no solution (p,u) of (1),(2),(3),(10),(11) exists on R^3 x [0, infinity).

A proof of any one of (A) to (D) wins. Note (C) and (D) allow a force; (A) and (B) do not.

## 2. Alpoge-Buckmaster (`tristanbuckmaster/navier-stokes`, commit `ad53419d`)

**Pins.** `lean/lean-toolchain`: `leanprover/lean4:v4.33.1`. `lean/lakefile.toml` and `lake-manifest.json`: Mathlib `rev = 0df444a360eaa60ab8c11dca51a86af692955474`. Same as our sandbox pin (4.33.1 / `0df444a3`). Licence: none.

**Structure.** `Challenge.lean` states the theorems with `sorry`. By design: the README says statement files use `sorry` and `Solution.lean` (18,474 bytes; **not read**) proves them from a library `lean/Breakdown/` (about 2,270 files, 600,000 lines, per README). `comparator.json` lists three theorems and permits only the axioms `propext`, `Quot.sound`, `Classical.choice`.

**Headline theorems in `Challenge.lean` (names and shape; no quotation).** All three are of the form "hypothesis implies conclusion":
1. `Breakdown.breakdown_on_space`: if `PeriodicSimilarityProfileExists` then `BreakdownOnSpace`.
2. `Breakdown.breakdown_on_torus`: if `PeriodicSimilarityProfileExists` then `BreakdownOnTorus`.
3. `Breakdown.breakdown_on_space_of_weak`: if `WeakPeriodicSimilarityProfileExists` then `BreakdownOnSpace`. (A weaker hypothesis, space only.)

**What the conclusion says (unfolded, all inside `Challenge.lean`; the base notions are Mathlib's `EuclideanSpace R (Fin 3)`, `fderiv`, `iteratedFDeriv`, `deriv`, `ContDiff`, `ContDiffOn`, `HasCompactSupport`, `lintegral`; I did not unfold those further).**
- `BreakdownOnSpace`: for every nu > 0 there is u0 on R^3 that is smooth, compactly supported (zero outside a ball), and divergence-free, such that there are **no** smooth (u,p) with: u and p smooth on [0,infinity) x R^3 (`ContDiffOn`); u(0,.) = u0; for all t > 0 and all x, du/dt + (u . grad)u = nu * Laplacian(u) - grad p (the Laplacian is built as a sum of second partials, `sumSecondPartialsAt`); div u = 0 for t > 0; and a constant C with the integral of |u(t,x)|^2 dx <= C for all t >= 0. **There is no force term at all** in this equation: it is the unforced equation.
- `BreakdownOnTorus`: for every nu > 0 there is smooth, divergence-free, period-1 u0 such that there are no smooth (u,p) as above with u(t, x+e_i) = u(t,x) for t >= 0. **Pressure is not required to be periodic**, and no energy bound (none needed on a torus).
- `IsSmoothSolution` is the shared definition behind both. The equations are asked for t > 0 only, with smoothness up to t = 0 and u(0) = u0; by continuity this is the same as asking at t = 0.

**What the hypothesis says.** `PeriodicSimilarityProfileExists` (defined in the same file) is: there exist smooth W(s,y) (vector) and q(s,y) (scalar) on R x R^3, a period P > 0, a linear isometry R of R^3 (reflections allowed) and a constant C such that
- W and q are smooth jointly in (s,y);
- R (reconstruction from the Lean residual formula, to be confirmed against the paper): d_s W + (1/2)W + (1/2)(y . grad)W - Laplacian(W) + (W . grad)W + grad q = 0 for all s,y. This is the usual "self-similar form" of Navier-Stokes with viscosity 1, which comes from rescaling space and time toward a blowup time;
- div W = 0;
- W(s+P, y) = R W(s, R^-1 y) (repeats in time up to a rotation or reflection);
- W is not zero everywhere;
- |j-th derivative of W| <= C/(1+|y|)^(j+1) for j = 0,1,2, and |grad q| <= C/(1+|y|)^3.
Everything here is already in Mathlib terms (`fderiv`, `iteratedFDeriv`, `deriv`); I did not need further files. The weak version asks for a weaker (distribution-style) solution with L^6, L^2 integrability bounds. The README says the formal decay bounds are stronger than the paper's display (1.3) but follow from it by standard estimates; I did not check that.

**PROVED versus ASSUMED.**
- The Lean theorems, **if** `Solution.lean` builds, say only: *if such a profile exists, then breakdown holds.* The profile existence is **assumed**. It is not proved anywhere in the repository.
- `lean/NOTICE` says no certificate (the finite data from which a profile would be built) is given in the package. Further theorems in the package (`certificate_orbit`, `extended_certificate_orbit`, the cell-layer theorems) turn "a certificate exists" into "a profile exists", again conditionally.
- Top-level `README.md`: the formalization "contains no data"; the certificate whose hash the paper gives is not in the repository and "will be released"; that it meets the conditions of Appendix B is verified by an interval-arithmetic computation (128-bit precision, Arb through FLINT) that is outside Lean and also not in the repository. The source of the paper is not in the repository either.
- So the Clay problem is **not** settled by anything Lean-checkable in this repository. It depends on an outside, unreleased computation, and on a reader trusting that the hypothesis is true (if it were false, the Lean theorems would be true but empty).
- `lean/README.md` says: the formalization came first, the paper was rewritten from it, and the Lean proofs "do not follow the proofs of the paper". Only the statements are shared. It also lists thirteen differences between the formal certificate and the paper's definition (checked "by reading", not formally).
- Top-level README, last paragraph (paraphrase): a patch of 20 November 2026 was applied to the cell-layer statements and dependent library proofs, and **the patched package was not rebuilt when the repository was assembled.** So even a clean-build claim cannot be assumed for this commit.

**Scan of the files I read** (only `Challenge.lean`, `comparator.json`, READMEs, NOTICE, lakefile, toolchain): `Challenge.lean` has exactly three `sorry` (lines 102, 105, 108: the three headline proofs, by design). No `axiom` and no `native_decide` in it. `Solution.lean` and the 2,270 library files were **not** scanned.

**Comparison with Clay (C) and (D), item by item.**
- Space: R^3 for (C); R^3 with period 1 for (D). Same.
- Viscosity: for every nu > 0. Clay takes a given nu > 0. Same (README: the paper itself treats nu = 1 and scales).
- Force: **f = 0.** Clay (C),(D) allow any smooth f with decay, so f = 0 is one allowed choice and also satisfies (5) and (9). A breakdown for f = 0 gives (C) and (D). It is the stronger form (and is in fact what (A) and (B) are about, so it would also refute (A) and (B)).
- Initial data (R^3): smooth, divergence-free, compact support. Compact support implies (4). A special case, so stronger.
- Initial data (torus): smooth, divergence-free, period 1. Matches (8).
- Solution class excluded (R^3): smooth u,p on [0,infinity) x R^3, equation, initial value, bounded energy. Matches (1),(2),(3),(6),(7); time interval [0,infinity) matches.
- Solution class excluded (torus): u periodic, p smooth but not required periodic. Clay's original (10),(11) only ask u periodic. The errata adds p periodic; this statement excludes a bigger class than the errata version, so stronger.
- Conclusion "no solution": proved for the class above only.

## 3. OpenAI (`openai/NavierStokesAndEuler`, commit `f9e8bc5b`)

**Pins.** `lean-toolchain`: `leanprover/lean4:v4.34.0-rc2`. Mathlib `rev 85e3a25e006c35636f0e53b0e9296caca2685bc0` (input tag `v4.34.0-rc2`). Not our pin. Licence: Apache-2.0. `lakefile.toml` also requires `leanprover/comparator` at `v4.34.0-rc2`.

**Statement source.** `ComparatorChallenges/NavierStokes.lean` is, by its own header, copied from Google DeepMind's Formal Conjectures `FormalConjectures/Millenium/NavierStokes.lean` at commit `8bf45ed70d48b2b2a501de9c00b26bfa38c573ee`, with imports and notation adapted. I did **not** read that upstream file, so I cannot say the copy is faithful; I read the copy only. Its two theorems are the challenge; they contain `sorry` by design (lines 277 and 284 of the challenge file). `NavierStokes/ComparatorSolution.lean` (32 lines) restates the same two theorems and proves each with one line that calls a "bridge" theorem in files I did not read. `ComparatorChallenges/NavierStokes.json` pairs the two, permits the same three axioms, and has `enable_nanoda: true`.

**Headline statements (Apache-2.0, quoted from commit `f9e8bc5b`, `ComparatorChallenges/NavierStokes.lean`):**

```
theorem navier_stokes_breakdown_R3 (nu : ℝ) (hnu : nu > 0) :
    ∃ (u₀ : ℝ³ → ℝ³) (f : ℝ³ → ℝ → ℝ³),
    InitialVelocityConditionDecay u₀ ∧ ForceConditionDecay f ∧
    ¬ (∃ v p, NavierStokesExistenceAndSmoothnessRn nu u₀ f v p)
```
```
theorem navier_stokes_breakdown_periodic (nu : ℝ) (hnu : nu > 0) :
    ∃ (u₀ : ℝ³ → ℝ³) (f : ℝ³ → ℝ → ℝ³),
    InitialVelocityConditionPeriodic u₀ ∧ ForceConditionPeriodic f ∧
    ¬ (∃ v p, NavierStokesExistenceAndSmoothnessPeriodic nu u₀ f v p)
```
These have **no hypothesis** other than nu > 0. They are unconditional statements.

**Unfolded (same file; in words).**
- `InitialVelocityConditionDecay`: u0 smooth, divergence-free (divergence = trace of the derivative), and every derivative of order m is at most C/(1+|x|)^K for every m and real K. This is Clay (4).
- `ForceConditionDecay`: f smooth on R^3 x [0,infinity) and every derivative of order m (in x and t together) is at most C/(1+|x|+t)^K. This is Clay (5) (the Frechet-derivative norm in place of separate partials; same strength up to constants, in my reading). **The force is a free, nonzero-allowed smooth function.**
- `NavierStokesExistenceAndSmoothness(Rn)`: equation (1) with the force term "+ f x t", for all x and all t >= 0 (time derivative taken one-sided at 0, `derivWithin ... (Set.Ici 0)`); div v = 0; v(x,0) = u0(x); v and p smooth on R^3 x [0,infinity); plus, on R^3, v(.,t) is square-integrable and the energy integral stays below one bound E for all t >= 0. This is Clay (1),(2),(3),(6),(7). The Laplacian and gradient are Mathlib's `Delta` and `gradient`; I did not read their definitions and assume they are the standard ones.
- `...Periodic`: same equations, v(.,t) of period 1 and **p(.,t) of period 1** (the file says this follows the Clay errata). `ForceConditionPeriodic`: smooth, period 1 in space, derivatives bounded by C/(1+t)^K (Clay (9)).

**What is proved versus assumed.** Per the README and `formalization.yaml` (self-reported): `sorry_count: 0`, axioms only `propext`, `Classical.choice`, `Quot.sound`, review status "self-assessed", produced by an agent. The README reports that the proof is complete, with no outside hypothesis. I checked none of that by building. Not read: `ComparatorDefinitions`, the bridge files, or the proof library (many large files). So I did not confirm the definitions the solution uses are the same as the challenge's; that is exactly what the Comparator tool is meant to check, and I did not run it.

**Scan of files I read** (challenge file, solution file, JSON, YAML, READMEs, lakefile): `sorry` appears in the challenge file only (the two intentional ones, plus a comment). No `axiom`, no `native_decide` in these. The rest of the repository was not scanned.

**Comparison with Clay (C) and (D), item by item.** It is the Clay statement, not a variant, as far as these statement files go.
- Space and viscosity: R^3 and torus; every nu > 0. Match.
- Force: general smooth f with Clay's decay (5) on R^3 and (8),(9) on the torus. Match. Not low regularity, not unforced.
- Initial data: (4) and (8). Match.
- Excluded solutions: smooth on [0,infinity), equation at all t >= 0, bounded energy (R^3); periodic u and periodic p (torus). Match, including the errata.
- Dissipation: ordinary Laplacian with nu. No fractional version here.
- One point to watch: the force is chosen after nu (the statement is "for every nu there exist u0 and f"), which is how Clay (C),(D) read.

## 4. Comparison table (vs Clay (C) and (D))

"Stronger" means the Lean statement implies the Clay item (a more specific witness, or a bigger class of solutions excluded). "Weaker" would mean the Lean statement does not imply it.

| Clay condition | Alpoge-Buckmaster | OpenAI |
|---|---|---|
| Space R^3 (C) | matches | matches |
| Space torus R^3/Z^3 (D) | matches | matches |
| Viscosity nu > 0 | matches (for all nu) | matches (for all nu) |
| Force exists, smooth, decay (5)/(9) | stronger: f = 0, which satisfies (5) and (9) | matches: general f with (5) / (8),(9) |
| Initial data smooth, div-free | matches | matches |
| Initial data decay (4) | stronger: compact support implies (4) | matches |
| Initial data period 1 (8) | matches | matches |
| Equation (1) and (2) | matches (no f term; for t > 0, plus t = 0 by continuity) | matches (with f, all t >= 0) |
| Smoothness (6) on R^3 x [0,infinity) | matches | matches |
| Bounded energy (7) on R^3 | matches (<= C) | matches (< E, plus L^2 at each t) |
| Periodic u (10) | matches | matches |
| Periodic p (errata) | stronger: p not required periodic | matches (p required periodic) |
| Time interval [0,infinity) | matches | matches |
| Conclusion is unconditional | **different: conditional** on `PeriodicSimilarityProfileExists`, not proved in the repository | matches: no hypothesis (claimed fully proved; not checked by me) |
| Fidelity of the base definitions (Laplacian, gradient, Mathlib `ContDiff`) | not determined: I did not unfold Mathlib's definitions | not determined: same reason; also relies on the upstream DeepMind file, not read |

The OpenAI file, as far as these statement files go, states the Clay problem outright; the Alpoge-Buckmaster file states "profile exists implies the Clay-type breakdown".

## 5. An earlier reading (B2)

Rechecked and confirmed from the files: headline theorems conditional on the profile; unforced; compactly supported smooth data; pins 4.33.1 / `0df444a3`; certificate and Arb check outside Lean and unreleased; 2,270 files and 600,000 lines; OpenAI Lean 4.34.0-rc2. One qualification: "conditional on a self-similar profile existing" is right, and the hypothesis is stronger than just "self-similar": it asks for a profile that repeats in time up to a rotation or reflection, with decay bounds. Not rechecked: OpenAI's "2,659 files, 33.7 MB" (I read no file counts for that repository).

## 6. What a full audit would still need

1. Read `Solution.lean` and the library for Alpoge-Buckmaster, scan all of it for `sorry`, `axiom`, `native_decide`; check the README's remark that the 20 Nov patch was never rebuilt. Needs a build (cluster-class memory and time per the README).
2. Run Comparator on both repositories to confirm solution definitions equal the challenge definitions. Not done.
3. For OpenAI, read the upstream Formal Conjectures file at `8bf45ed7` and compare it with the copy, and read `ComparatorDefinitions` and the bridge files.
4. Read the Mathlib definitions of `Delta` (Laplacian), `gradient`, `fderiv` trace, and `ContDiffOn` for vector functions at the two pinned Mathlib revisions.
5. Read both papers and compare the Lean hypothesis and conclusions with the papers' theorems. For Alpoge-Buckmaster, check the README's rate "(T-t)^(-1/4)" against the standard scaling (-1/2) that the Lean profile equation (as I read it) implies. I could not reconcile these two and have not read the paper.
6. Obtain the Alpoge-Buckmaster certificate (paper says "will be released") and re-run the interval-arithmetic check independently. Without it the hypothesis is unverified.
7. Check whether the Alpoge-Buckmaster hypothesis could be false or vacuous.
8. Re-read the Clay PDF itself (not the extract) to settle the garbled formulas in (1), (4), (5), (7), (9), and the errata numbering.

---

## Kernel-fix note (18 December 2026)

A kernel soundness bug was reported in July 2026 (leanprover/lean4 issue 14576, fixed by pull request 14577 on 28 July; hardening in 14631 on 1 August): for a nested inductive type the kernel did not type-check the parameter arguments of the nested occurrence, so an ill-typed parameter could carry a projection with the wrong structure name and an axiom-free proof of False could be accepted.

From commit ancestry (reading only, nothing compiled), these toolchains contain the fix: 4.32.2, 4.33.0-rc2, 4.33.0, 4.33.1, 4.34.0-rc1, 4.34.0-rc2, 4.34.0, 4.34.1, 4.35.0-rc2, 4.35.0, 4.36.0. These do not: 4.32.1 and earlier, and 4.33.0-rc1. How far back the bug goes is not determined.

The proofs discussed in this note are pinned to toolchains in the "contain the fix" list. Boundary: no older toolchain is downloaded, so our regression test runs on post-fix toolchains only; it can show our kernels reject the reproducer, not that the test would catch the bug. This note is a source-only reading and compiled nothing.

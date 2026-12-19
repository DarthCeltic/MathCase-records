> **Derived view.** This is the 18 December 2026 static audit text with four small edits for publication: the local
> folder path of the held tree, two mentions of where the scan scripts were kept (now pointing at the scripts in this
> bundle), and the heading of the closing kernel-fix note, which no longer names an author. Nothing else was changed.
> The audit is a source-only reading: see RECORD.md for what was re-run on 19 December and what was not.

# Beal static audit, 18 December 2026

**What this is and is not.** A source-only reading of a held copy of the openai/math Lean tree. Nothing was compiled or run. No Lean, lake, Docker or build, and nothing from the tree was executed. This is a static scan, not a proof replay. It says nothing about whether the proof checks. Nothing was downloaded: I read metadata and small text files through `gh api` and one public web page. The scan scripts are in this bundle (`scan_lean.py`, `walk_refs.py`, `stripmod.py`). Nothing in the tree was changed.

Tree: a held copy of the audited repository. Its `.git/HEAD` read `d8a83e95f2784780115951f4e26343f0de305676`, and its `.git/config` had origin `https://github.com/openai/math.git`. I read those two files as text and did not run git.

## 1. Findings, most important first

1. **File parity is exact.** All 935 held files match commit d8a83e95f278 by git blob hash: 935 match, 0 differ, 0 extra. None needed LF normalisation (0 CRLF files). "Missing" has no meaning here, because the held tree is a sparse subset (see finding 2). The 928 `.lean` files are among the 935. The other 7 are: root `LICENSE`, `lean/LICENSE`, `lean/lake-manifest.json`, `lean/lean-toolchain`, `lean/docs/385.md`, and `lean/ComparatorChallenges/{Beal,FermatLastTheorem}.json`.
2. **The held tree is a sparse slice of a very large repo, not the whole repo.** Remote `lean/OAI/NumberTheory` alone has 43,467 files. We hold 923 of them, plus 1 Combinatorics, 1 SetTheory, 4 ComparatorChallenges and 1 docs file. The slice is exactly the import closure of the FLT module (finding 7). Nothing outside it can affect the two theorems, at the import level.
3. **The statements match the public ones.** The tree's Beal statement `BealConjecture.beal_conjecture` is word-for-word the formal-conjectures definition `bealConjecture`. The tree's FLT theorem is Mathlib's own `FermatLastTheorem`. See the table in section 3.
4. **The Lean proof is not the paper's proof.** OpenAI's own scope document `lean/docs/385.md` says so: "The Lean proof of Beal's conjecture differs from the proof in the first paper". The paper's source is `preprints/Beals-conjecture-and-primes-of-order-three-December-14-2026/build/main.tex`. Its proof uses these steps:
   - a 2^57 exhaustive search;
   - Eisenstein-integer factoring for two cubes;
   - Bruin's published computer results for the exponents 4 and 5.

   The Lean tree has no `2^57` anywhere. It splits by exponent triple ("signature") into modules named Pair, TwoCubes, Edwards, Mordell and Klein. It closes these with kernel sieves. See section 5.
5. **No banned constructs.** Zero hits for `axiom`, `admit`, `native_decide`, `Lean.ofReduceBool`, `Lean.trustCompiler`, `unsafe`, `implemented_by`, `extern`, `csimp`, `#eval`, `run_cmd`, `initialize` or `bv_decide`. The only 2 `sorry` hits are the placeholders in the two ComparatorChallenges statement files, which are meant to be replaced by the solution modules. Details in section 4.
6. **`decide +kernel` is used.** It appears 24 times in 13 modules, all under Beal. It makes the Lean kernel itself evaluate large boolean checks. It is not `native_decide`, so it adds no trusted compiler, but it is heavy machine computation. The paper has no matching step, apart from the C++ search.
7. **The import cone is almost everything.** The Beal GCD module imports 924 of the 925 OAI modules. Only `OAI.NumberTheory.Beal.FermatLastTheorem` is outside it. The Beal proof imports modules from `Transcendence` (214 modules, 69,513 lines), `ExtendedRiemannHypothesis` (47) and `ABC` (7). Those imports show only that the files are linked, not that the proof uses them. The scope document says the Lean formalisation "does not cover the main results of the other three papers". Whether the Beal proof really needs the shared price, tensor and place machinery is not settled by this scan.
8. **The build runs code.** `lean/lakefile.lean` contains `run_cmd`, `unsafe`, `IO.Process.output` calls to `git clone`, `git checkout` and `git apply`, and a `post_update` hook. It also pins about 30 outside git dependencies and applies "compatibility patches" from a `patches/` folder, which we do not hold. A reader who builds this runs those. Do not build outside a sandbox. The scan excludes this file from the module counts below, and its `unsafe` and `run_cmd` are not in the "0" figures in finding 5.
9. **The public check page agrees with my counts.** I counted 925 OAI modules and 176,218 lines. The GCD closure is 924 modules and 176,178 lines. This matches https://math.mit.edu/~drew/beal/. The page compared source text and ran kernel replays. It did not check the paper.

## 2. Pin and identity

- `lean/lean-toolchain` reads `leanprover/lean4:v4.34.1`.
- `lean/lake-manifest.json` pins mathlib at `d13f23b723b8a846827a245b89c10fc7d3f11612`. That matches the reported d13f23b7.
- Remote commit tree: read with `gh api repos/openai/math/git/trees/d8a83e95f2784780115951f4e26343f0de305676`. Root entries are `.github`, `CONTENTS.md`, `LICENSE`, `README.md`, `history.md`, `lean`, `overview.pdf`, `overview.tex`, `preprints`, `reasoning_traces`.
- The recursive listing was truncated (the repo is huge). I walked subtrees of `lean/OAI/{NumberTheory,Combinatorics,SetTheory}`, `ComparatorChallenges`, `docs` and `lean/` itself, and none of those was truncated. So every one of the 935 held files was compared against its own remote blob hash.
- Held inventory: 935 files, 8,727,606 bytes (about 8.7 MB). Of these, 928 are `.lean`, of which 927 are modules: 925 OAI and 2 ComparatorChallenges. The 928th `.lean` file is `lakefile.lean`. The held breakdown is: 923 NumberTheory, 1 Combinatorics, 1 SetTheory, 4 ComparatorChallenges, 1 docs, 4 top files in `lean/` (`LICENSE`, `lakefile.lean`, `lake-manifest.json`, `lean-toolchain`), and the root `LICENSE`.
- Beal folder: 655 held, 655 on remote. ABC 7 of 333, ExtendedRiemannHypothesis 47 of 631, Transcendence 214 of 11,725. Everything else is not held.
- **SHA-256 manifest.** Sorted lines of `path<TAB>sha256-of-file`, LF-joined, over all 935 files: `ea037a16dd86c7cc77d8e62f3e013b02580299ea9e735105fbaf6bed302a0dd1`. The same with git blob SHA-1 instead: `76f0752162c4c712c3f590c7da32396113f4eef18f53743edd092587eb73ff34`.
- **Licence.** The `LICENSE` file is Apache License 2.0, a permissive licence. I quote the few statements below, with attribution to openai/math at d8a83e95f278. The challenge files carry the Formal Conjectures Authors' Apache 2.0 header, marked "This file was modified".

Statement files, for re-identification (SHA-256, then git blob SHA-1):

| File | SHA-256 | blob |
|---|---|---|
| `lean/OAI/NumberTheory/Beal/GCD.lean` | `5ff7f5bae21d21035c3fda6a10a76537ebd52ea9e91850ccfb8e4648b80db8a6` | `9a18f2d1b428` |
| `lean/OAI/NumberTheory/Beal/FermatLastTheorem.lean` | `a16fd15e2d91c16e2546414430338c4306667befee169656d136a1920ea4f0fb` | `4226e5882378` |
| `lean/OAI/NumberTheory/Beal/Main.lean` | `fb552b582243cc81b32b4abc31c76f1262b12ec46599edbc8ba48f2dc9eb5fae` | `31b30a96676b` |
| `lean/ComparatorChallenges/Beal.lean` | `2e4ed8b5901ee6ae39be335874d5e455a0984dd2009f9e2dc7e397e3d90424a9` | `11bb73aaf64a` |
| `lean/ComparatorChallenges/FermatLastTheorem.lean` | `0e961f67571a87990206274bfbbabd7b7c8a559b089b33cd29b3992a3abc8223` | `1e59cb76e8e8` |
| `lean/docs/385.md` | `20a1564b9ba42881dbe85cf2f0122c903132e59c763ddcaea426afc5c3eed29a` | `8f7262b83276` |

## 3. The statements

A **natural number** (ℕ) in Lean is 0, 1, 2, ... A **gcd** is the greatest common divisor.

Tree, `OAI.NumberTheory.Beal.Main`, theorem `OAI.NumberTheory.Beal.conjecture`:
`∀ a b c x y z : ℕ, 0 < a → 0 < b → 0 < c → 3 ≤ x → 3 ≤ y → 3 ≤ z → a ^ x + b ^ y = c ^ z → ∃ p : ℕ, Nat.Prime p ∧ p ∣ a ∧ p ∣ b ∧ p ∣ c`

Tree, `OAI.NumberTheory.Beal.GCD` (the Comparator target; the Comparator is a tool that checks a proof proves exactly the challenge statement). The `definition_names` list in `Beal.json` is empty, so the Comparator pins only the theorem name:
```
def bealConjecture : Prop := ∀ {A B C x y z : ℕ},
    A ≠ 0 → B ≠ 0 → C ≠ 0 → 2 < x → 2 < y → 2 < z →
    A^x + B^y = C^z → 1 < Finset.gcd {A, B, C} id
theorem beal_conjecture : bealConjecture
```
The proof takes a prime `p` from `conjecture` and shows `p` divides the gcd, which is nonzero.

| Aspect | Tree `BealConjecture.beal_conjecture` (GCD.lean) | Tree `OAI.NumberTheory.Beal.fermatLastTheorem` | formal-conjectures `beal_conjecture` | Mathlib `FermatLastTheorem` | Classical Beal / paper Thm 1.1 |
|---|---|---|---|---|---|
| Variable types | A B C x y z : ℕ | n : ℕ, then a b c : ℕ (Mathlib's definition) | A B C x y z : ℕ | n : ℕ, a b c : ℕ (`FermatLastTheoremWith ℕ n`) | positive integers (paper: x,y,z positive integers; i,j,k integers) |
| Positivity of bases | A ≠ 0, B ≠ 0, C ≠ 0 (same as positive in ℕ) | a ≠ 0, b ≠ 0, c ≠ 0 | A ≠ 0, B ≠ 0, C ≠ 0 | a ≠ 0, b ≠ 0, c ≠ 0 | positive |
| Exponent condition | 2 < x, 2 < y, 2 < z (so ≥ 3) | `n ≥ 3` (one common exponent) | 2 < x, 2 < y, 2 < z | `∀ n ≥ 3` | all exponents > 2 (paper: ≥ 3) |
| Equation | A^x + B^y = C^z | a^n + b^n = c^n is impossible | A^x + B^y = C^z | `a ^ n + b ^ n ≠ c ^ n` | x^i + y^j = z^k |
| Conclusion | `1 < Finset.gcd {A,B,C} id` | no solution (the theorem is Mathlib's constant `FermatLastTheorem`) | `1 < Finset.gcd {A,B,C} id` | no solution | a common prime divides all three |
| Exponent 0, 1, 2 | excluded | excluded (n ≥ 3) | excluded | excluded | excluded |
| Zero, negative bases | excluded; negatives cannot occur in ℕ | same | same | same | excluded |
| Base 1 | allowed (e.g. A = 1) | allowed | allowed | allowed | allowed |

**Differences found.**
- The tree's final statement and the formal-conjectures statement are identical. The `def bealConjecture` text in `GCD.lean` and in `ComparatorChallenges/Beal.lean` matches the formal-conjectures lines at both the pinned commit 9ffa7bd5a460 and `main` (file SHA-256 `029df562...` for main, whose last commit touching the file is b82068059201 on 2026-12-17). The comparator file is a modified copy: attributes and `module` are removed, and only the body is kept.
- Gcd form versus prime form. For positive A, B, C, `1 < gcd` is equivalent to "some prime divides all three". The tree proves the prime form (`Main.conjecture`) and derives the gcd form in `GCD.lean`.
- Paper: "x,y,z positive integers; i,j,k ∈ ℤ, i,j,k ≥ 3". This is the same set as exponents `> 2` in ℕ. The FLT theorem is Mathlib's constant itself, so it matches by construction. The tree proves FLT from Beal via `fermatLastTheoremWith_of_fermatLastTheoremWith_coprime`.
- Mathlib `FermatLastTheoremWith` (`Mathlib/NumberTheory/FLT/Basic.lean` at d13f23b7): `∀ a b c : R, a ≠ 0 → b ≠ 0 → c ≠ 0 → a ^ n + b ^ n ≠ c ^ n`. `FermatLastTheorem := ∀ n ≥ 3, FermatLastTheoremFor n`. Read at https://api.github.com/repos/leanprover-community/mathlib4/contents/Mathlib/NumberTheory/FLT/Basic.lean?ref=d13f23b723b8a846827a245b89c10fc7d3f11612.
- Formal-conjectures source: `gh api repos/google-deepmind/formal-conjectures/contents/FormalConjectures/Wikipedia/BealConjecture.lean` (equal at the pinned ref and at main). Its docstring says "common divisor", but the formal statement is `1 < Finset.gcd`.
- No mismatch found. A clean match is a valid finding.
- Not confirmed: how the Comparator treats a challenge definition whose name is not in `definition_names`. The texts are identical, so this does not matter here.

## 4. Banned-construct scan

Method. I scanned the 927 module files with a small state machine, in Python run with `-I`. It blanks out `--` line comments, nested `/- ... -/` block comments (including doc comments), string literals and raw strings, and character literals. It then counts whole-word tokens, not preceded by `.`, a backtick, or `«`. `lakefile.lean` is excluded and read by eye. Counts are tokens, so a few may be words inside identifiers I did not exclude. A bigger risk is a token I did not think to count.

| Construct | Count | Modules |
|---|---|---|
| axiom, admit, native_decide, Lean.ofReduceBool, Lean.trustCompiler, unsafe, implemented_by, extern, csimp, #eval, run_cmd, initialize, macro_rules, bv_decide | 0 | none |
| sorry | 2 | ComparatorChallenges.Beal, ComparatorChallenges.FermatLastTheorem (placeholders) |
| opaque | 2 | OAI.NumberTheory.ABC.Witt.Vec, ...Transcendence.Tensor.Diagonal.BoundCore |
| partial | 3 | ...Transcendence.Tensor.Diagonal.Bound |
| elab | 11 in 9 modules | Beal.Numerics, Beal.Klein.{Params, PhysicalPackTactic, Verify}, Beal.Rate.Tactic, Beal.Tactic.{InlineNat (2), PackedRing}, Beal.WindowPrice.{CostReduction, Transfer (2)} |
| macro | 2 | Beal.Edwards.Klein |
| syntax | 3 | Beal.Rate.Tactic (2), Transcendence.Tensor.Diagonal.Bound |
| elab_rules | 1 | Transcendence.Tensor.Diagonal.Bound |
| set_option | 529 in 507 modules | `autoImplicit` 476, `maxHeartbeats` 28 (23 modules), `exponentiation.threshold` 19, `Elab.async` 5, `maxRecDepth` 1 (Beal.Mordell.Fast) |
| attribute [ ... ] | 81 | `instance` 63, `local instance` 12, `simp` 3, `local simp` 3. No unusual targets (no `reducible` tricks, no `implemented_by`). |
| decide +kernel | 24 in 13 modules | Beal.Edwards.Verify, Klein.{Box, InitialRun, PhysicalBounds, SieveVerifyBoxes, SieveVerifySyzygy, Verify}, Pair.{Divisibility, FifthDescent, FifthSplit, Verify, WheelProof}, TwoCubes.Sieve |

`maxHeartbeats` and `exponentiation.threshold` raise limits for heavy kernel work. The `elab` and `macro` hits are custom tactics. One is `inline_nat` in `Beal/Tactic/InlineNat.lean`, whose docstring says "This elaborator is not trusted, of course: you still have to prove the equality." Custom tactics run arbitrary Lean meta-code at build time but still produce terms the kernel checks. `Lean.ofReduceBool` and `native_decide` do not appear, so the "standard axioms only" claim is plausible, but only a `#print axioms` run settles it. The public page says that run passed (see item 7).

## 5. Paper versus Lean

- Scope document: `lean/docs/385.md` (in the tree). Title "Beal's conjecture and powerful progressions". It says:
  - Lean proves Beal for positive integers with exponents ≥ 3, and FLT follows by reducing to coprime bases.
  - "The Lean proof of Beal's conjecture differs from the proof in the first paper, and the formalization does not cover the main results of the other three papers."
  - It links `Beal/Main.lean#L31-L44`, `Beal/GCD.lean#L33-L47` and `Beal/FermatLastTheorem.lean#L32-L38` for the proof, the gcd form and FLT.
  - It does not say how the proofs differ. It does not mention any computation.
- Paper source: `preprints/Beals-conjecture-and-primes-of-order-three-December-14-2026/build/main.tex` (166,823 bytes, SHA-256 `186ac2dc...8c8a`), read as text through `gh api` raw. I did not fetch the 684 KB PDF. The paper's outline:
  - at most one exponent equal to 3: use the "primes of order three" height bound M < 2^57, plus a finite search ("Lemma finite computation", C++ in `verification/direct/direct.cpp`);
  - two cubes: Eisenstein-integer factoring, a descent for three cubes, and exponents 4 and 5 taken from Bruin's computer-assisted results.
- Lean `Main.lean`'s docstring: "The spectral inequality bounds primitive sums. The signature split combines these bounds with descent and finite exclusions for the small exponents." Its header: "The original computations used Python, NumPy and SymPy. Lean checks the finite computations here."
- Lean proof, from `Main.lean`: `Spectral.inequality` (a proved theorem, not a hypothesis; `SpectralBound/Inequality.lean`) feeds `conjecture_of_signature_families`. That is split into `Pair.exclude`, `exclude33k` (the (3,3,k) family), `Edwards.exclude345`, `Mordell.exclude34` and `Klein.finite347`.
- Paper step to Lean module, by name only:
  - spectral height inequality: paper sections 4 to 7 (about 2,000 lines of its source); Lean `Cyclic/*`, `Gauss/*`, `Calibration/*`, `JetBounds/*`, `Jets/*`, `SpectralBound/*`. This looks like the shared structure, but the match is by name only, not read.
  - two cubes and Eisenstein: Lean `Eisenstein/*`, `TwoCubes/*`.
  - Bruin's exponents 4 and 5: Lean `Eisenstein/Case334` and `Descent334`. A docstring there says "For prior work on the (3,3,4) signature, see Bruin".
  - the 2^57 search: no Lean counterpart found.
- Names in Lean that the paper does not use: the paper source has 0 hits for Klein, Edwards, sieve, wheel and syzygy, and 1 hit for Mordell. These Lean modules (`Klein`, `Edwards`, `Mordell`, `Pair`, `Calibration`, `ProbeCalculus` and others) are named and structured differently from the paper's sections. `ProbeCalculus` is the largest Beal folder (69 modules, 10,676 lines) and has no obvious paper counterpart by name.
- The paper's README says its proof "is independent of the enumeration of powerful pairs", and that the computation supplement reproduces the finite searches in Sections 2 and 7. That is separate from the Lean proof.
- I did not read module bodies in enough depth to claim which parts of the Lean proof follow the paper's argument. The statement "differs" rests on OpenAI's scope document and the missing 2^57 step.

## 6. Import cone (static)

An import closure is an upper bound on what a proof can use. It is not a proof dependency cone, since a module can be imported and unused.

- Modules: 927 in total. OAI: 925. ComparatorChallenges: 2. The only outside import root is Mathlib (682 import lines).
- Closure of `OAI.NumberTheory.Beal.GCD`: 924 of 925 OAI modules (176,178 lines). Outside it: 1, which is `...Beal.FermatLastTheorem` (the FLT module imports GCD, nothing imports it).
- Closure of `...Beal.Main`: 923 modules. Outside: GCD and FermatLastTheorem.
- Closure of `...Beal.FermatLastTheorem`: all 925.
- GCD closure by area: Beal 654, Transcendence 214, ExtendedRiemannHypothesis 47, ABC 7, Combinatorics.WeakComposition 1, SetTheory.CountableIncompleteness 1.
- Beal modules that import outside Beal include `Beal.Frobenius`, `LocalModel`, `ScaledModel`, `Segre`, `Spectral`, `Weighted`, and most of `Cone`, `Gauss`, `Jets` and `Degree`. They import `Transcendence.Arith.Place.*`, `ExtendedRiemannHypothesis.Price.*`, `Transcendence.Tensor.*` and `ABC.Witt.*`.
- Because the held tree was cut to the FLT closure, it contains only these modules. A smaller true dependency cone could exist, but this scan cannot show it.

## 7. Heavy computation sites, mapped against the paper

Counts are for all 925 OAI modules (all inside the GCD cone): `decide` 674 tokens in 151 modules, `rfl` 4,115 in 596, `norm_num` 559 in 149, `decide +kernel` 24 in 13, numerals of 12 or more digits 14 in 6 modules, numerals longer than 20 digits 5 in 4 modules, `simp ... decide := true` 0, `Nat.decEq` 0. The 21+ digit numerals: `Klein.Params` (2), `Pair.FifthSplit`, `Rate.Ladder` (the constant `cap = 100000000000000000000`), `Rate.Pair`. `rfl` is mostly ordinary proof plumbing and not evidence of heavy computation, so I did not rank by it.

Top ten modules by `decide` + `norm_num` + big numerals, Beal and elsewhere:

| Rank | Module | decide | +kernel | norm_num | rfl | What it closes (by name) |
|---|---|---|---|---|---|---|
| 1 | Beal.Eisenstein.Descent334 | 28 | 0 | 0 | 12 | small case checks in the (3,3,4) descent |
| 2 | Beal.Pair | 25 | 0 | 0 | 5 | exponent-pair exclusion facts (1 big numeral) |
| 3 | Beal.Cyclic.Directions | 1 | 0 | 23 | 1 | numeric bounds for cyclic covers |
| 4 | Beal.Klein.GeometryLift | 14 | 0 | 9 | 0 | Klein-quartic geometry facts |
| 5 | Transcendence.Tensor.Diagonal.GrammarStep | 22 | 0 | 0 | 16 | grammar-step finite facts (outside Beal; imported only) |
| 6 | Transcendence.Tensor.Diagonal.GrammarExpand | 20 | 0 | 0 | 9 | same family |
| 7 | Transcendence.Tensor.Flat.Profile | 0 | 0 | 20 | 20 | profile numerics |
| 8 | Beal.Cyclic.DegreeSixBound | 2 | 0 | 17 | 5 | degree-six height bound constants |
| 9 | Beal.Cyclic.DegreeTwelveBound | 5 | 0 | 14 | 10 | degree-twelve height bound constants |
| 10 | Transcendence.Tensor.Diagonal.PatchStraighten / Beal.Edwards.Bounds | 5 / 0 | 0 | 13 / 17 | 11 / 0 | patch facts / Edwards bound numerics |

The biggest single computations are the 13 `decide +kernel` modules. By Beal folder, with module counts and lines in section 8:

| Cluster (Lean) | Machine computation | Paper or scope doc mentions a matching step? |
|---|---|---|
| `Klein` (45 modules, 7,210 lines; `Params`, `Verify`, `SieveVerify*`, `Box`, `InitialRun`, `PhysicalBounds`) | `decide +kernel` over finite sieve tables, "mask" residue tests, candidate tables, boxes of models, certificates (Lean `Params` docstring: "only their proven properties can be used; there's no trust in how they were generated") | Paper source: no mention of Klein, sieve or the box tables. Appears only in Lean. Its exclusion of signature (3,4,7) matches `Klein.finite347` in `Main`, which the scope doc does not describe. |
| `Edwards` (11 modules, 1,884 lines; `Verify`: `loop 300`, `loop 768` by `decide +kernel`) | exhaustive kernel loop for the (3,4,5) exclusion | Paper cites Siksek–Stoll for (3,4,5) as literature (1 mention). The scope doc is silent. Lean only. |
| `Pair` (13 modules, 1,654 lines; `Verify`, `WheelProof`, `FifthSplit`, `FifthDescent`, `Divisibility`, `Sieve`) | kernel sieves ("wheel" proofs), residue checks mod 31 and others | Closest paper analogue is the 2^57 search, a C++ program run outside Lean. The Lean search is a different kind of object. Not described in the scope doc. |
| `TwoCubes/Sieve` | `decide +kernel` verifying `checks = true` | The paper's two-cubes section uses Eisenstein arguments and Bruin's cited results; a Lean sieve is not mentioned. |
| `Eisenstein/Descent334` + `QuarticCube` (46 `decide`) | small finite case closures | Paper mentions (3,3,4) only as prior work. Lean only. |
| `Cyclic`, `Degree`, `Calibration`, `Rate` (`Rate.Ladder`, `Rate.Pair`, numerals with 21+ digits) | `norm_num` on rational and real constants for local height bounds | The paper has a section evaluating local constants ("Evaluation of the two constants"; "Evaluating the local tests"). Likely corresponds, but I did not compare the numbers. |
| `Tactic/InlineNat`, `PackedRing`, `Rate/Tactic`, `Klein/PhysicalPackTactic` | custom elaborators that make kernel computation cheaper | Lean engineering only. |
| Transcendence (214 modules), ERH (47) | `decide` 250, `norm_num` 236, `rfl` 2,363 in Transcendence | Belongs to other papers in the release (scope doc: not covered). |

Docstring for Lean's `Main.lean` itself says the original computations were in Python, NumPy and SymPy and that Lean re-checks them. So some of the Lean-only computations may be data computed outside Lean and then verified inside Lean.

## 8. Beal folder sizes

Beal total: 655 modules. The biggest folders by lines:

| Folder | Modules | Lines |
|---|---|---|
| ProbeCalculus | 69 | 10,676 |
| Klein | 45 | 7,210 |
| JetBounds | 34 | 6,105 |
| Calibration | 44 | 6,022 |
| Mordell | 14 | 5,685 |
| Profile | 30 | 4,891 |
| Cyclic | 32 | 4,355 |
| Cone | 28 | 4,070 |
| Jets | 25 | 3,793 |
| Degree | 20 | 3,786 |

## 9. What the public checks cover

Source: https://math.mit.edu/~drew/beal/ (opened 2026-12-18; page dated 2026-12-15; by Andrew Sutherland of MIT, using Claude Code, per the page).
- Statements compared:
  - the Beal challenge statement against the same-named declaration in formal-conjectures, by source text only (not compiled);
  - the FLT statement is Mathlib's `FermatLastTheorem`, and the page says the challenge file adds no definitions.
- Reported sizes: 925 modules, 176,218 lines on top of Mathlib; the Beal solution module's closure is 924 modules and 176,178 lines. My counts match both exactly.
- Checks the page says it ran: a no-network sandbox build with Lean v4.34.1; `#print axioms` (only propext, Classical.choice, Quot.sound); kernel replays of all 925 modules with leanchecker and lean4lean; export comparisons with con-leche, con-ron and nanoda (nanoda is disabled in OpenAI's configuration, `"enable_nanoda": false`); `lake comparator` and standalone Comparator; all "Your solution is okay!". The page notes an out-of-memory failure on a first export run, and that lean4lean could not read the v4.34 exports.
- Is the paper's statement among them? No. The page compares only the Lean statements against formal-conjectures and Mathlib. It states that its results "cover the Lean statements and proofs, not whether those statements faithfully represent the published papers". The page refers to the scope document for the difference between Lean and the paper.
- Where the page says "925 modules", I count the OAI modules only. The 2 ComparatorChallenges modules are extra.
- I read the page through a summarising fetch tool. The figures above are what it returned and match my local counts. I did not see the page's raw text.

## 10. Not checked

- Whether the proof compiles or its axioms are standard. That is a build (`#print axioms`) and needs a sandbox. I only know that the banned tokens do not appear.
- Whether any hypothesis is hidden inside a `structure` or `def ... : Prop` that is used as an assumption. I did not trace `conjecture_of_signature_families`, `global_of_spectral`, `localBridge` and the other inputs to `Main.conjecture` to their proofs, only their imports. A static scan cannot show that a definition of an assumption is trivial or false.
- The paper was read only at the level of the source's section headings and the proof-of-Beal section (about lines 113 to 360 and 683 to 712 of `main.tex`), not the whole text. I did not read the PDF. The step-to-module map in section 5 is by names and docstrings, not by reading proofs.
- The `patches/` folder (28 files on remote) and the 30 outside dependencies in `lakefile.lean` and `lake-manifest.json` were not read; I do not hold them. They are build inputs, outside the Lean source, and a build would use them.
- `formalization.yaml` was read only near the Beal and FLT entries (it lists comparator config `ComparatorChallenges/Beal.json`, declaration `BealConjecture.beal_conjecture`, file `OAI/NumberTheory/Beal/GCD.lean`, and the FLT equivalent). I did not read the `CONTENTS.md` family 385 entry (the file is 672 KB).
- Token counts in section 4 and 7 come from a stripped text scan, not the Lean parser. The "decide" token includes uses like `by decide` on tiny goals. No claim is made about how long any step takes.
- No local Mathlib was consulted; Mathlib's definition came from GitHub at the pinned commit.
- Not done: any comparison of the C++ search in the paper's `verification/` folder with Lean's sieves (I only read its README).

## Follow-up: what the Beal proof actually references

Same rules: text only, nothing compiled or run from the tree, nothing downloaded. Script: `walk_refs.py` with `stripmod.py` in this bundle (run with `python -I`, tree path as argument; `replay.py graph` reruns it).

### Method
- I stripped comments and strings (same state machine as section 4, now length-preserving).
- I cut every file into declarations (theorem, lemma, def, abbrev, structure, class, inductive, instance, opaque). A declaration runs from its keyword to the next declaration or the next `namespace`, `section`, `end`, `open`.
- I tracked `namespace`/`end` and `open` lines. Each identifier in a declaration's text (signature and body) was resolved by trying: the enclosing namespace prefixes, then opened namespaces, then the bare name. Dotted names fall back to shorter prefixes.
- The graph has 19,211 declarations and 67,063 reference edges. A cross-check counting line-start declaration keywords found 19,239, so about 99.9 percent of declarations were captured.
- Start: `OAI.NumberTheory.Beal.conjecture` (Main.lean). The same walk from `BealConjecture.beal_conjecture` and from the FLT theorem differs by 1 to 3 declarations.

### 1. Reached set
- **6,966 declarations in 645 modules** are reachable from `conjecture`. Of the 925 OAI modules, 280 are never reached. The import closure said 924 (section 6).
- Reached by folder: Beal 529 modules; Transcendence 83 (of 214 held); ExtendedRiemannHypothesis 26 (of 47); ABC 5 (of 7); `Combinatorics.WeakComposition` 1; `SetTheory.CountableIncompleteness` 1.
- 1,068 of the 6,966 reached declarations are outside the Beal folder: Transcendence 866, ExtendedRiemannHypothesis 131, ABC 56, the rest in the two single modules. 402 Beal declarations refer directly to something outside Beal.
- 124 Beal modules are never reached (for example `Calibration.MarkerBounds`, `Degree.Determinant`, `Cyclic.BridgeInterpolate`). The import closure over-counts, as expected.

### 2. Chains into each folder, and what the far end is
Every chain starts `Beal.conjecture -> Beal.Spectral.inequality`. Names below drop the `OAI.NumberTheory.` prefix. I spot-checked the first hop of the ABC, ERH and Transcendence chains in the source text with `rg`, and they exist.

**ABC (5 modules reached: `LogRootDiscriminant`, `Witt.Basic`, `Witt.Eval`, `Witt.Shape`, `Witt.Vec`).**
- `Beal.conjecture -> Spectral.inequality -> SpectralBound.bound -> SpectralBound.targetR -> ABC.logRootDiscriminant`. The far end is a definition: log of |discriminant| divided by the degree of a number field (docstring: "The logarithmic root discriminant"). It enters the spectral bound's target. The source is `Beal/SpectralBound/Discriminant.lean`, which uses `ABC.logRootDiscriminant K` directly.
- `... Jets.jets -> Jets.lower -> Jets.Build.place -> Jets.Build.Placed -> ABC.Witt.W.teich`, and via `Jets.Build.realized -> Jets.Build.high -> ABC.Witt.W`. The far ends are Witt vectors (truncated Witt vectors of length `s`, the Teichmüller lift): definitions and lemmas only (`W.map_teich`, `W.ghost_dvd`, `W.slot_*`).
- No declaration in the ABC folder named or documented as the abc conjecture or a bound on abc triples was reached. This is algebra machinery.

**ExtendedRiemannHypothesis (26 modules, all under `ExtendedRiemannHypothesis.Price.*`; 131 declarations).**
- `... Cone.costs -> Cone.Proof.leg_discount -> ExtendedRiemannHypothesis.logBot_of_ne_zero`: a lemma about a logarithm valued in `WithBot ℝ`.
- `... Gauss.existence -> Gauss.exists_core -> ExtendedRiemannHypothesis.ColdPrice.exists_pf`: theorem in `Price.Global`, docstring "Arithmetic price comparison (`r:input`, finite form). Build one price on the algebraic closure of ℚ".
- `... Calibration.calibrate -> Cone.Costs -> Cone.Body.taps -> ExtendedRiemannHypothesis.View`: structure "A system of site-local views". Also `View.supp_copies`, `View.comap_encode` (lemmas).
- Reached modules include `Price.Arch`, `Price.ProductFormula`, `Price.Height.*`, `Price.View.*`, `Price.Soft`, `Price.Global`. These are "price", "view" and height machinery. No reached declaration mentions Riemann, zeta or a hypothesis statement. The folder name is misleading: what the Beal proof reaches is shared infrastructure, not a Riemann-type theorem.

**Transcendence (83 modules, 866 declarations: lemma 380, def 192, theorem 189, abbrev 61, structure 33, class 8, inductive 3).**
- `Beal.conjecture -> Cyclic.global_of_spectral -> Emb.exists_comp_eq` (an embedding into an algebraically closed field extends over an algebraic extension), `Transcendence.Arith.Adelic.Defs`.
- `... Cyclic.Bridge.field_bound -> Transcendence.Arith.FinPlace` ("Finite places, represented as prime ideals"), `Transcendence.Arith.Place.Defs`.
- `... Calibration.calibrate -> Segre.saturated -> Transcendence.Arith.mem_pPlaces`; `... Cone.costs -> Cone.Proof.cost_atom -> Transcendence.Tensor.Plane` (abbrev in `Transcendence.Tensor.Price`).
- By subfolder: Schanuel 465 declarations (namespaces `Schanuel.Cube`, `Schanuel.TensorHeight`, `Schanuel.TensorPrice`, `Schanuel.ThermalPrice`), Tensor 211, Arith 181, Shared 7, PeriodRelations 1 (`Score.Sectors`), Basic 1. A reached `Schanuel.TensorPrice.Laws` has the docstring "Auxiliary law package for the Schanuel proof". These are height and price lemmas stored under the Schanuel name.
- No reached declaration names or documents a Schanuel, transcendence or periods conjecture or theorem. No `Main`, `Final` or `Theorem` module of these folders was reached. 0 reached declarations outside Beal mention "conjecture", "Riemann", "zeta" or "abc" in docstring or module name (the one "schanuel" hit is the `Laws` docstring above). Reached declarations in these folders are only lemma, theorem, def, abbrev, structure, class, inductive, opaque pieces.
- Docstrings are sparse, so "what kind of statement" is from names, kinds and the few docstrings only. I did not read each lemma.

### 3. `global_of_spectral` and the other named inputs
`Main.conjecture` is a chain of proved theorems. Each of the ones below is a `theorem` (not an axiom, not a `def ... : Prop` left unproven) in the tree:
- `Cyclic.global_of_spectral (hsi : SpectralInequality) (hlb : LocalBridge) : Global Shape.Local` (`Cyclic/Bridge.lean`). 11 references. It builds a Galois number field, uses `IsAlgClosed.exists_pow_nat_eq` and `Transcendence.Arith` embedding lemmas (`Emb.exists_comp_eq`), `cyclic_framed`, `field_bound`. Its two hypotheses are discharged in `Main.conjecture` by:
  - `@Spectral.inequality` for `hsi`. `SpectralInequality` is defined in `Spectral.lean` as the real inequality "for every Galois totally complex number field K and every input `s`, `s.Bound`", where `Bound` is a finite sum over finite places bounded by an expression with `log ‖det‖`. It is not `True` and not an empty type.
  - `localBridge` for `hlb` (`Cyclic/LocalEstimate.lean`, proved by cases on `active`/`inactive`/`light` using `active_slope`, `witness_inactive`, `Witness.mark`, `Witness.zero`). 5 references.
- `Spectral.inequality` (`SpectralBound/Inequality.lean`, 16 references) is a theorem. Its body names these proved inputs: `Cone.costs`, `bose`, `univBose`, `profiles`, `Degree.penaltyTheory`, `WindowPrice.from_inputs` (with `Gauss.existence`, `WindowPrice.sensorFormula`), `Jets.jets`, `SpectralBound.source`, `NeutralSubstitution.rule` with `PrimeEstimate.result`, `SpectralBound.bound`, `Calibration.calibrate`.
- Bundled assumptions: seven classes are `class ... : Prop` and are used as instance hypotheses: `Cone.Costs`, `Bose`, `UnivBose`, `Profiles`, `Degree.PenaltyTheory`, `Degree.SegreTheory` and `JetAPI K`. In this reading each is supplied by a named theorem: `Cone.costs`, `bose`, `univBose`, `profiles`, `Degree.penaltyTheory`, `Degree.segreTheory`, `Jets.jets`. The only global instance attribute on these is `attribute [instance] Profiles.laws` (a projection), plus local `attribute [local instance] Cone.costs` in `ProbeCalculus` files. I found no `instance : Costs := ...` style hand-supply.
- `PrimeEstimate.result` (4 references) has fields `theta`, `mertens` and `exists_prime`, with the names `pnt` and `mertens` (prime number theorem and Mertens estimates). The held modules import only Mathlib from outside the tree, so these must be tree declarations or Mathlib results. I did not trace `pnt` and `mertens` further, so which one is not settled by this scan.
- The remaining inputs of `conjecture_of_signature_families` are `rationalBounds` (6 references), `degreeSix_of_global` (19), `Cyclic.degreeTwelve_of_global` (5), `exclude33k`, `Pair.exclude`, `Edwards.exclude345`, `Mordell.exclude34`, `Klein.finite347`. Each is a proved theorem taking `global : Global Shape.Local` or the degree bounds as arguments, which are produced upstream from `global_of_spectral`.
- Scan of all 6,966 reached declarations for trivial discharges: 0 with a `: True :=` result or a `: Prop := True` definition; `trivial` appears in 13; `Empty`/`IsEmpty` in 9; `Unit`/`PUnit` in 54; `Subsingleton` in 12; `False.elim`/`absurd` in 5. The hits I looked at (for example `Beal.Mordell.Check.no_sieve`, `Transcendence.Schanuel.TensorHeight.LocalExpansion.trivial`) are ordinary proof steps or small cases. I did not read all of them, and I make no claim that none is a problem.
- Report, not a verdict: in this reading, no hypothesis-shaped argument on the main path is discharged by `True`, an instance of an empty type, or an `axiom`. That rests on the name resolution below and does not replace compiling the proof.

### 4. Limits
- A name walk misses references that go through instances (a class used implicitly), notation and macros, `simp` and `aesop` sets, `@[simp]` lemmas, and tactics that find lemmas by search (`simp`, `omega`, `positivity`, `gcongr`, custom tactics like `inline_nat`). Dot-notation on a variable (`h.trans`, `s.Bound`) cannot be resolved without types, so structure fields and class projections are mostly invisible. Both directions of error are possible, but missing edges mean the true dependency set could be larger, not smaller.
- It can over-count through name clashes: a bare name that exists in several namespaces resolves to the first match. Only 4 declaration names are duplicated in the tree (they are kept apart), and 367 anonymous instances have no name that other declarations could use. The `open`-handling is approximate, for example `open A in`, `open scoped`, `export` and `variable`-bound names.
- A declaration's "body" includes its signature, so a name in a docstring-free type counts. A mention in a statement does not prove the proof uses the result.
- I did not parse Lean, expand macros or check types. All claims are from text.
- The "far end" descriptions are from kinds, names and the few docstrings only.

### Answer
As far as static reading shows, yes: the Beal theorem references ERH, ABC and Transcendence material, but only as infrastructure. From `Spectral.inequality`, `Cyclic.global_of_spectral`, `SpectralBound.bound`, `Cone.costs`, `Gauss.existence`, `Jets.jets` and `Calibration.calibrate`, the proof reaches 83 Transcendence modules (Arith places and gauge, Tensor, Schanuel height lemmas), 26 `ExtendedRiemannHypothesis.Price.*` modules, and 5 ABC modules (`logRootDiscriminant` and Witt vectors). None of them is a statement of ERH, the abc conjecture or Schanuel's conjecture. They are definitions and lemmas with proofs. This does not show the final results of those papers are used.

---

## Kernel-fix note (18 December 2026)

A kernel soundness bug was reported in July 2026 (leanprover/lean4 issue 14576, fixed by pull request 14577 on 28 July; hardening in 14631 on 1 August): for a nested inductive type the kernel did not type-check the parameter arguments of the nested occurrence, so an ill-typed parameter could carry a projection with the wrong structure name and an axiom-free proof of False could be accepted.

From commit ancestry (reading only, nothing compiled), these toolchains contain the fix: 4.32.2, 4.33.0-rc2, 4.33.0, 4.33.1, 4.34.0-rc1, 4.34.0-rc2, 4.34.0, 4.34.1, 4.35.0-rc2, 4.35.0, 4.36.0. These do not: 4.32.1 and earlier, and 4.33.0-rc1. How far back the bug goes is not determined.

The proofs discussed in this note are pinned to toolchains in the "contain the fix" list. Boundary: no older toolchain is downloaded, so our regression test runs on post-fix toolchains only; it can show our kernels reject the reproducer, not that the test would catch the bug. This note is a source-only reading and compiled nothing.

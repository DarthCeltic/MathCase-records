# MathCase records

The records behind MathCase results. Each bundle is a folder under `bundles/`
with a `RECORD.md` (what it shows, what it does not, the caveats, how to replay
it) and a `SHA256SUMS` manifest of every file in it. Sealed files, such as saved
outputs and receipts, are copied byte for byte and never edited.

The MathCase software and its public documentation are in the
[MathCase repository](https://github.com/DarthCeltic/MathCase).

## Bundles

| Bundle | What it shows | Status | Caveats | Replay |
| --- | --- | --- | --- | --- |
| [`erdos-396-lean-file-check`](bundles/erdos-396-lean-file-check/) | A third-party Lean file for Erdős problem 396 compiled on Lean 4.35.0-rc2 with Mathlib: three standard axioms only, two bundled kernels replay it, three changed statements are rejected (exit 1) and a planted `sorry` shows `sorryAx` | Record and identity check; compile not re-run (last run 18 Dec 2026) | File not included (third-party, unlicensed); only the first 16 hex digits of the hash of the copy the compiled file was made from were checked against the hashed copy; one edit to the statement line; does not judge whether the problem is solved | `python replay.py identity --file PATH`, `python replay.py procedure` |
| [`conway-99-t27-orbit-matrix`](bundles/conway-99-t27-orbit-matrix/) | Two SAT refutations (DRAT, each checked by drat-trim) for the two cycle layouts of the T = 27 case of an order-3 automorphism of an srg(99,14,1,2) | Replays (regenerate, proof check, re-solve) | A statement about the formulas; the link to all orbit matrices rests on paper arguments not checked by the proofs; other cases not covered; prior work may already exclude order-3 automorphisms; 74 MB of formulas and proofs are not in Git | `python replay.py regenerate`, `check-proofs`, `solve` |
| [`beal-lean-static-audit`](bundles/beal-lean-static-audit/) | A source-only audit of a public Lean formalization of Beal's conjecture at one commit: statement match, banned-token scan, size and heavy-computation map, paper-versus-Lean differences | Replays (file identity, token counts, reference graph; no Lean) | Static reading only: nothing compiled, so no claim that the proof checks or is correct; reached-set figures and statement comparisons last run 18 Dec 2026, not re-run | `python replay.py manifest|scan|graph --tree DIR` (DIR = clone of the audited repository at the commit) |
| [`zarankiewicz-k33-lower-bounds`](bundles/zarankiewicz-k33-lower-bounds/) | Z(11,21;3,3) >= 116 and Z(11,22;3,3) >= 121: two named matrices with no 3 x 3 all-ones submatrix, checked by an independent program and by the Lean kernel | Replays (regenerate, plain check, Lean in a container) | Lower bounds only; the paper's upper bounds were not checked; matrices not compared with the paper's figure | `python replay.py regenerate`, `plain`, `lean --image IMAGE` |
| [`catchup-even-totals`](bundles/catchup-even-totals/) | Exact values of the game Catch-Up on {1..N} for N = 0 to 28 from three separately written programs; every even total tested is a draw | Finite computation, replays | Not a proof for all N; no Lean certificate; N = 21 to 28 were published earlier by another repository (cited); one machine | `python replay.py` in the bundle folder |
| [`lean-kernel-14576-regression`](bundles/lean-kernel-14576-regression/) | Regression test: Lean's kernel rejects the reproducer from a closed soundness issue (14576) on 4.33.1 and 4.35.0-rc2 | Replays (4.33.1 in a container) | No positive control: no pre-fix toolchain is held, so it does not show the test would have caught the bug; reproducer fetched from the public issue, not copied | `python replay.py IMAGE` in the bundle folder |
| [`navier-stokes-statement-brief`](bundles/navier-stokes-statement-brief/) | A text-only statement brief: two public Lean repositories' headline Navier–Stokes statements compared item by item with the Clay problem text | Reading only; nothing compiled or re-run (last read 18 Dec 2026) | Not a check of any proof or a verdict on anyone's work; proof files not read; one repository's theorems are conditional on an assumed profile; release copy differs from the working copy by one removed header sentence, one replaced file name and two narrowed claim sentences (listed in RECORD.md) | none (a reading); fetch the files listed in section 0 of BRIEF.md at the two commits |
| [`rule30-ignition-relay`](bundles/rule30-ignition-relay/) | Rule 30 PR [#910](https://github.com/WolframInstitute/Rule30PrizeKit/pull/910) and six [MathCase](https://github.com/DarthCeltic/MathCase) companion chapters. The [approved revision of #914](bundles/rule30-ignition-relay/APPROVED-914.md) lowers the 27-bit bound from 54 to 52 extra zeros, and the general seven-bit bound from 21 to 19. | Historical receipt checks and a separate source pin for the approved revision | Sufficient bounds only. Different hypotheses. No prize problem solved. Lean checks reported separately. | `python -I -B replay.py identity --relay RELAY --companion COMPANION --returns RETURNS` |

## Verify a bundle

```
python -I -B scripts/verify_bundle.py bundles/<name>
python -I -B scripts/verify_bundle.py --all
```

The first checks one bundle's files against its manifest; `--all` also checks
that this table names exactly the folders that exist.

## Licences and contributing

Code and Lean files are Apache-2.0; records and write-ups are CC BY 4.0;
third-party material keeps its own terms (see [NOTICE](NOTICE)). To report a
failed replay or a sentence that claims too much, see [CONTRIBUTING.md](CONTRIBUTING.md).

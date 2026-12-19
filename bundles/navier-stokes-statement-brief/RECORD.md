# Navier–Stokes: do two public Lean repositories state the Clay problem? A text-only statement brief (18 December 2026)

**Result: a reading of statement files, not a check of any proof.** The brief compares the Clay Millennium problem text (Fefferman) with the headline Lean statements in two public repositories, `openai/NavierStokesAndEuler` (commit `f9e8bc5b38b6e212696e8a30e3e91517af887bbd`) and `tristanbuckmaster/navier-stokes` (commit `ad53419de079eb8f95f60313473374624a348546`). `BRIEF.md` is the brief.

## What this does and does not show

- **It shows, from reading text only:**
  - the OpenAI statement files, as copied, state the Clay breakdown problem with no hypothesis other than nu > 0;
  - the other repository's three headline theorems are conditional: they say "if a self-similar profile exists, then breakdown holds". The existence of the profile is assumed in the repository; per its own README the certificate behind it and an outside interval-arithmetic computation are not in the repository;
  - the item-by-item comparison table of the statements with Clay's conditions (matches, stronger, different), and eight things a full audit would still need.
- **It does not show:**
  - that any proof in either repository builds, is correct, or contains no `sorry`, axiom or `native_decide` outside the few files that were read. `Solution.lean` and the proof libraries were not read or scanned;
  - that either Lean statement is faithful to the Clay problem beyond the comparison of the statement files. The definitions of the Laplacian, gradient and smoothness in Mathlib were not read, and the OpenAI file is a copy of an upstream file that was not read;
  - anything about whether the Millennium problem is solved. Neither repository's claim was checked, and this record takes no position on anyone's proof. The brief is a statement brief, not a verdict.
- **Nothing was compiled or run.** The brief says so in its first paragraph. Its Clay formulas are the writer's reconstruction from an extract in which symbols were lost (marked R in the text).

## What was and was not re-run for this record

Nothing was re-run for this record: the sources were read on 18 December 2026 (single files fetched read-only by commit from the two repositories, and one Clay text file), and that is the last time any of it was checked. The pinned commits above identify exactly what was read; the file list is in section 0 of the brief.

## Relation to the original brief

`BRIEF.md` is a release copy of the 18 December working copy (SHA-256 `0cdb09e065d430f80999e154d45eea5348f927eb0f59b8d27b6325d92ee6cf38`, 21,300 bytes), which is kept unchanged elsewhere. Release copy: SHA-256 `976d3a023dd3a50c3c6ccc24e7741b8b26665ad91b492c7bd1259195ddea2c94`, 21,237 bytes. It differs in these places only:

1. One header sentence of the working copy is removed.
2. The file name of an earlier working note, cited in section 0 as the source of the "earlier reader's note", is replaced by "An earlier reading of the same repositories (not included here)"; the heading of section 5 is changed to match.
3. The heading of the closing kernel-fix note no longer says who added it.
4. Two claim sentences are narrowed to what the text supports. Section 3: the sentence saying the proof is full and carries no outside hypothesis now reads "The README reports that the proof is complete, with no outside hypothesis." Section 4, last line: "Statements with a conditional hypothesis are the whole difference:" is dropped, and the OpenAI file "states the Clay problem outright" now carries "as far as these statement files go".

No other word of the brief was changed. Names of the two audited repositories and their owners are kept: they are citations of the audited work.

## Third-party material

- About twenty lines of two theorem statements are quoted from `ComparatorChallenges/NavierStokes.lean` at the OpenAI commit above. Terms: Apache-2.0 (the file header reads "Copyright 2026 The Formal Conjectures Authors", modified by the repository's author). The Apache-2.0 text is this repository's `LICENSE`.
- The other repository has no licence file, so nothing is quoted from it; its statements are described in ordinary notation with declaration names.
- The Clay problem text is cited by address, not copied.

## Files

`BRIEF.md` (the release copy), `RECORD.md` (this file), `SHA256SUMS`.

## Replay

None: this is a reading. A reader repeats it by fetching the files listed in section 0 of `BRIEF.md` at the two commits and comparing them with the brief's statements.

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

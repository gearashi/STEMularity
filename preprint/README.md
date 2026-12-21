# Progress maps for collaborative research with AI

**Project: STEMularity · Methods draft 0.1 · 20 December 2026 UTC**

[Read the PDF](Progress-maps.pdf) · [Editable bundle](https://github.com/gearashi/STEMularity/raw/refs/heads/main/preprint/Progress-maps-bundle.zip) · [SHA-256 checksums](SHA256SUMS.txt)

A researcher discovers a failed step. What would the next contributor need in order to build on that discovery? This paper follows one example through evidence collection, a counterexample, a corrected proof and independent review. Appendix A contains short prompts that work without this app.

The paper describes the 19 December community build. Its proposed comparison of research methods has yet to run. This is a preprint. OpenAI Codex assisted with writing and testing. The paper has not undergone independent peer review.

## Reproduce the example

Extract the ZIP into a fresh folder. It includes the identical PDF, editable Markdown, standalone HTML, typesetting code, source snapshot, license notices, expected results and offline tests. The paper's README explains how to rebuild it.

From the extracted folder, use Python 3.10 or newer.

```sh
python -I -B -X utf8 community/validate.py community/example.json --digest
python -I -B -X utf8 replay.py
```

Compare the output to `checks.json`. The validator rejects four structural errors but accepts an incorrect equation. The direct calculation tests 121 pairs. The initial rule fails 100 times and the corrected one passes all 121. Section 5 supplies the proof.

Use the archived kit to reproduce these results and the [current kit](../community/) for new contributions. [Report a correction](https://github.com/gearashi/STEMularity/issues/new?template=05-review.yml) with a page number and the exact step to check.

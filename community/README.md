# Contribute one useful piece to a STEMularity progress map

Start with a question you can make clearer. A single search with a recorded outcome, a request for an inaccessible reference, or one reproducible check is a useful contribution. A map can describe an open problem even after all its known sources have been checked.

[Read the method](METHOD.md) · [Inspect a worked example](example.json) · [Copy the starter](starter.json) · [Field definitions](schema.json) · [Review a contribution](REVIEW.md)

## Try it in five minutes

Work from the project root, with the kit in `community/`. The commands use Python 3.10 or newer and its standard library. On Windows, `py -3` can replace `python`. You can also edit the files in a plain text editor and ask another person to validate them.

1. Read the [short practice source](sample.html). The [example](example.json) separates a few numerical trials, a general argument and a changed question. All sample people and requests are illustrative. Never request the fictional supplement or submit the example.
2. Check the example and generate a local preview. Pick an unused folder name.

```sh
python -I -B community/validate.py community/example.json --require submitted --export my-preview
```

3. Open `my-preview/proposal-preview.json`, `Read ledger.csv`, `Search log.csv` and `Still to fetch.csv`. The proposal retains the cards, exact checks, dependencies and route tests. The projection shows how those contributions can fit the map. Its root status stays undecided and its sources await acceptance.

Nothing is downloaded, installed, uploaded or merged by this command. Rerunning it with the same folder name protects your first preview.

## Start a real contribution

Download the draft for the problem in the app, or copy `starter.json` as `contribution.json`. Use the current public catalogue ID and title, preserving case. Replace the practice statement with the exact question in your own words. Include quantifiers, assumptions and the part you are addressing. Look for a previous contribution first. Skip entries the project has deferred.

Keep the supplied arrays. Add just the entries you can support. Name yourself with a public alias in `contributor`. For AI assistance, describe the model, date, tools and which checks you performed yourself in the relevant outcome, reading card or review. Keep personal data and local paths out of every field.

### Search for missing evidence

Run the [search planner](search/README.md) on public terms. Replace the demonstration ID and title.

```sh
python community/search/plan.py --id demo.series --title "Square summable complex series" --out my-plan
```

The plan supplies candidate queries. Keep a search in `searches` only after you have actually tried it. Record the database, query, real UTC date and outcome including any filters and limits. Record incomplete coverage, failed access and searches with zero hits. Use the map’s aliases and failed routes to decide what to look for next. Separate a journal publication from an earlier preprint.

### Request an inaccessible work

If a work is missing, including a paywalled work, put its citation in `still_to_fetch`. Give it a short local reference, identify the problem or item it would help, and specify the best legitimate route. For example, use a DOI and the edition to request through a library. Set `paywalled` to `yes`, `no` or `unknown`. Use `STF <problem> <author> <year> <short title>.pdf` as the suggested filename when the original is a PDF. The other allowed extensions are `.djvu`, `.ps` and `.html`.

Only a confirmed free source may have a plain HTTPS address in `source`. Keep query strings, credentials and tracking parameters out. For an arXiv PDF use an exact version in Google's `storage.googleapis.com/arxiv-dataset` collection. Never direct a downloader to arXiv itself. Check the project’s blocked-host list and do not follow redirects. Leave an identifier or library route when unsure. Nobody needs to pay, upload a paper, share a login or bypass access controls.

### Add a result, a check or a new route

Use the [method](METHOD.md) for full readings, proof checks and testable routes. Keep a partial reading in your private working notes. Convert it to a card only after checking the complete original. A request cannot be cited as evidence. You may submit an original, clearly labelled conjecture or proposed argument without supporting documents. List ordered checks for every claim.

### Validate and hand off

1. Save UTF-8 JSON. Keep `stage` at `draft` while working. Set it to `submitted` when you have a statement, a public contributor alias and at least one concrete addition. This is a local readiness label.
2. Run the validator. It reports the location of the first problem. A passing check verifies structure and consistency. Verification of the mathematics, originality, rights and identity requires review.

```sh
python -I -B community/validate.py contribution.json --require submitted
python -I -B community/validate.py contribution.json --digest
```

3. Review your proposed public text. [Project: STEMularity](https://github.com/gearashi/STEMularity) accepts proposals through GitHub pull requests. Fork the repository if needed. Add **only the JSON file** on a new branch under `contributions/<problem-id>/<unique-slug>.json`. Use a concise unique filename such as `2026-12-19-check-index-bounds.json`. Open a pull request against `main`. Summarize the changed question or evidence, the remaining gap and any AI assistance.
4. Use the [pull request template](PR_TEMPLATE.md). Keep originals, private notes, restricted links, executable content and personal data off the branch. Only share text you are entitled to contribute under the repository's content terms. A second reader can follow the [review guide](REVIEW.md). A merged proposal still needs the catalogue maintainer’s edition decision.

## Quick field guide

| Section | Required information |
| --- | --- |
| `problem` | `id`, `title` and `statement`. The statement may be empty in a draft. |
| `searches` | One completed attempt per row with `database`, `query`, `date` and `outcome`. |
| `documents` | One exact edition per reference. Include full coverage, reader, date, unit notes and card. Optional `sha256` identifies the bytes. |
| `items` | Small claims or questions, in parent and prerequisite order. A source reference points to one numbered unit with an explanation of its use. |
| `routes` | One proposal per target, including its boundary, obstacle, changed assumption or technique, test and stopping rule. |
| `still_to_fetch` | One missing edition per reference, linked to its primary target by `needed_for`. Mention any other affected items in the citation note. |
| `reviews` | Independent assessments of exactly this version. Leave empty until review. |

Use ISO dates such as `2026-12-19`. IDs start with an ASCII letter or digit and otherwise use letters, digits, dots, underscores or hyphens. Use separate short IDs like `paper-1` for references, placing DOI and arXiv identifiers in the citation. Keep titles and descriptions plain text. Files are limited to 16 MiB each. If necessary, split independent contributions while keeping each referenced card complete. See the [schema](schema.json) for every field, type and limit.

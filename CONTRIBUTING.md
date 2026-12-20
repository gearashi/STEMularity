# Contribute a progress map update

Pick one question and make the next check easier. You can contribute a search result, a missing citation, a complete reading, a counterexample or a new approach with a test that could rule it out.

[Contributor kit](community/) · [Map method](community/METHOD.md) · [Field definitions](community/schema.json) · [Review guide](community/REVIEW.md)

## Try the example offline

Use Python 3.10 or newer from the repository root. The tools use the standard library. On Windows you can use `py -3` in place of `python`. On macOS or Linux you can use `python3`.

Read the [practice source](community/sample.html) and compare it with the [worked proposal](community/example.json). Check the example locally with this command.

```sh
python -I -B -X utf8 community/validate.py community/example.json --require submitted
```

The example is fictional. Keep it out of real submissions. The [kit walkthrough](community/README.md) also shows how to generate a private preview.

## Prepare your proposal

1. Pick an eligible entry from the [problem list](https://gearashi.github.io/STEMularity/#page=list). Check existing map items and [pull requests](https://github.com/gearashi/STEMularity/pulls) for overlap. Open **Contribute** and download **Starter JSON**. You can also copy [starter.json](community/starter.json) and fill in the exact public ID and title.
2. Save a working copy as `contribution.json`. Use a public alias, state the question precisely and identify the part you checked. Keep `stage` at `draft` while working. Add only material you can support. Identify AI assistance, tools used and which steps you checked yourself.
3. Follow the [method](community/METHOD.md) for your evidence. Keep cited editions distinct. Record gaps and objections even when a later approach works.

| If you… | Include… |
| --- | --- |
| Search for evidence | The [source](community/search/README.md), actual query, UTC date, limits and outcome. A generated plan counts only after you run the search. |
| Cannot access a paper | A `still_to_fetch` entry with the citation, edition, affected item and a legitimate route such as a DOI or library request. |
| Read an original | Check every page visually, including equations, figures, notes, appendices and references. Record one note per page or HTML section and link the exact evidence to the item. Label named book chapters accurately. |
| Check a claim | The exact assumption, step and reproducible test, with any failing case. A failed argument can leave the underlying question open. |

Keep personal details, private links, credentials, local paths and original publications out of all public text. Write in your own words and share only material you can contribute under the [content terms](LICENSE-CONTENT).

## Validate and submit

Set `stage` to `submitted` when the proposal is ready for review. Run both commands on the final file.

```sh
python -I -B -X utf8 community/validate.py contribution.json --require submitted
python -I -B -X utf8 community/validate.py contribution.json --digest
```

The validator checks structure and internal consistency. The digest identifies the content under review. Neither command sends anything to GitHub.

1. Fork [STEMularity](https://github.com/gearashi/STEMularity) and create a new branch from `main`.
2. Add **one new JSON file** at `contributions/<problem-id>/<unique-slug>.json`. Use a lowercase filename with letters, digits and single hyphens. For example, a check on the Skolem Problem might use `contributions/cs.lo.skolem-problem/check-stopping-bound.json`. Verify the problem ID matches the file contents. Exclude previews, search outputs, scripts and attachments.
3. Open a pull request against `gearashi/STEMularity` on `main`. Fill in the [template](.github/PULL_REQUEST_TEMPLATE.md), including the digest, unresolved questions and checks another reader can repeat. If an agent helps prepare your changes, review them before authorizing any upload.

An [independent reviewer](community/REVIEW.md) checks the precise revision and its sources. A maintainer decides how accepted work appears in a later edition. Merging a proposal does not by itself change the problem’s verdict.

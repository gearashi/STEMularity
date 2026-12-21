# Contribute a progress map update

Pick one question and make the next check easier. You can contribute a search result, a missing citation, a complete reading, a counterexample or a new approach with a test that could rule it out.

[Contributor kit](community/) · [Map method](community/METHOD.md) · [Field definitions](community/schema.json) · [Review guide](community/REVIEW.md)

## Choose how to contribute

Use a [GitHub issue](https://github.com/gearashi/STEMularity/issues/new/choose) for an idea, question, report or work in progress. A pull request is for a specific file change ready to review. Anyone can start with an issue. You do not need to reserve a task first.

| What you have | Where to start | If a change is ready |
| --- | --- | --- |
| A task or result, including a failed route | [Work unit](https://github.com/gearashi/STEMularity/issues/new?template=01-work-unit.yml) | [PR template](.github/PULL_REQUEST_TEMPLATE/work-unit.md) |
| Missing step or status correction | [Progress map](https://github.com/gearashi/STEMularity/issues/new?template=02-map.yml) | [PR template](.github/PULL_REQUEST_TEMPLATE/progress-map.md) |
| Instructions or model guidance | [Prompt](https://github.com/gearashi/STEMularity/issues/new?template=03-prompt.yml) | [PR template](.github/PULL_REQUEST_TEMPLATE/prompt.md) |
| Search results or a missing edition | [Source](https://github.com/gearashi/STEMularity/issues/new?template=04-source.yml) | [PR template](.github/PULL_REQUEST_TEMPLATE/sources.md) |
| An objection or a request for another reader | [Review](https://github.com/gearashi/STEMularity/issues/new?template=05-review.yml) | Comment on the exact revision |
| A new problem, title or duplicate | [Catalogue](https://github.com/gearashi/STEMularity/issues/new?template=06-catalogue.yml) | Compare both statements |
| A website, desktop or contributor tool problem | [Bug](https://github.com/gearashi/STEMularity/issues/new?template=07-bug.yml) | [PR template](.github/PULL_REQUEST_TEMPLATE/software.md) |
| A feature or a simpler workflow | [Suggestion](https://github.com/gearashi/STEMularity/issues/new?template=08-suggestion.yml) | Link the discussion to the change |
| A translation or notation problem | [Language](https://github.com/gearashi/STEMularity/issues/new?template=09-language.yml) | Include the language and location |
| A question about getting started | [Help](https://github.com/gearashi/STEMularity/issues/new?template=10-help.yml) | Describe the first unclear step |

### Follow a work unit

1. Find the public problem and item ID. Search the [work unit queue](https://github.com/gearashi/STEMularity/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22work%20unit%22) and [open pull requests](https://github.com/gearashi/STEMularity/pulls) for the same target. Comment on an existing discussion when it matches.
2. State one check, the evidence needed and what outcome would change the next step. Post a brief update when you finish or need another reader. A partial result can leave a useful question for the next person.
3. For a map change, follow the JSON instructions below and link the issue in the PR description with `Refs #123`. Record the exact revision and evidence the reviewer checked. A maintainer decides the outcome and includes accepted work in a later public edition. Closing an issue alone leaves the research verdict unchanged.

Choose the PR description that fits your change from the table. Copy it into the description, or add `&template=work-unit.md` to a GitHub comparison URL that already contains `?expand=1`, substituting the appropriate template filename. The default description covers map JSON.

Keep tool and documentation changes separate from map data. For website or desktop code that is absent from this contributor repository, use a bug or suggestion issue. Public submissions should omit private data, private chats, keys and articles. Share a citation and legal access route for missing papers.

## Progress map submissions

### Try the example offline

Use Python 3.10 or newer from the repository root. The tools use the standard library. On Windows you can use `py -3` in place of `python`. On macOS or Linux you can use `python3`.

Read the [practice source](community/sample.html) and compare it with the [worked proposal](community/example.json). Check the example locally with this command.

```sh
python -I -B -X utf8 community/validate.py community/example.json --require submitted
```

The example is fictional. Keep it out of real submissions. The [kit walkthrough](community/README.md) also shows how to generate a private preview.

### Prepare your proposal

1. Pick an eligible entry from the [problem list](https://stemularity.github.io/#page=list). Check existing map items and [pull requests](https://github.com/gearashi/STEMularity/pulls) for overlap. Open **Contribute** and download **Starter JSON**. You can also copy [starter.json](community/starter.json) and fill in the exact public ID and title.
2. Save a working copy as `contribution.json`. Use a public alias, state the question precisely and identify the part you checked. Keep `stage` at `draft` while working. Add only material you can support. Identify AI assistance, tools used and which steps you checked yourself.
3. Follow the [method](community/METHOD.md) for your evidence. Keep cited editions distinct. Record gaps and objections even when a later approach works.

| If you… | Include… |
| --- | --- |
| Search for evidence | The [source](community/search/README.md), actual query, UTC date, limits and outcome. A generated plan counts only after you run the search. |
| Cannot access a paper | A `still_to_fetch` entry with the citation, edition, affected item and a legitimate route such as a DOI or library request. |
| Read an original | Check every page visually, including equations, figures, notes, appendices and references. Record one note per page or HTML section and link the exact evidence to the item. Label named book chapters accurately. |
| Check a claim | The exact assumption, step and reproducible test, with any failing case. A failed argument can leave the underlying question open. |

Keep personal details, private links, credentials, local paths and original publications out of all public text. Write in your own words and share only material you can contribute under the [content terms](LICENSE-CONTENT).

### Connect to an existing map item

Give the live item ID, edition and link in the issue or pull request. Mention the existing ID in your written explanation if needed. A proposal can be validated offline, so its structured references stay within the file.

| JSON field | Allowed targets |
| --- | --- |
| `parent` | The problem ID or an earlier item in this proposal |
| `depends_on` | Distinct earlier items in this proposal. Use `[]` if there are none. |
| `routes[].item` and `still_to_fetch[].needed_for` | The problem ID or any item in this proposal |

### Validate and submit

Set `stage` to `submitted` when the proposal is ready for review. Run both commands on the final file.

```sh
python -I -B -X utf8 community/validate.py contribution.json --require submitted
python -I -B -X utf8 community/validate.py contribution.json --digest
```

Check that the first command prints **Valid submitted structure**. The CLI treats `--require submitted` as a minimum. Intake accepts exactly `submitted`. Reserve `checked` for independent review. Substitute the actual path to your file in both commands.

The validator checks structure and internal consistency. The digest identifies the content under review. Neither command sends anything to GitHub.

1. Fork [STEMularity](https://github.com/gearashi/STEMularity) and create a new branch from `main`.
2. Add **one new JSON file** at `contributions/<problem-id>/<unique-slug>.json`. Use a slug of at most 96 characters before `.json`, with lowercase letters, digits and single hyphens between words. Avoid reserved device names like `con` and `aux`. For example, a check on the Skolem Problem might use `contributions/cs.lo.skolem-problem/check-stopping-bound.json`. Verify the problem ID matches the file contents. Exclude previews, search outputs, scripts and attachments.
3. Open a pull request against `gearashi/STEMularity` on `main`. Fill in the [template](.github/PULL_REQUEST_TEMPLATE.md), including the digest, unresolved questions and checks another reader can repeat. If an agent helps prepare your changes, review them before authorizing any upload.

An [independent reviewer](community/REVIEW.md) checks the precise revision and its sources. A maintainer decides how accepted work appears in a later edition. Merging a proposal does not by itself change the problem’s verdict.

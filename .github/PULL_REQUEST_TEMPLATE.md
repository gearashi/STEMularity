## Contribution type

- [ ] Work unit or research result
- [ ] Progress map or status correction
- [ ] Sources or Still to Fetch
- [ ] Prompt change
- [ ] Contributor tool or documentation

**Related issue or earlier discussion**

For a [tool or documentation change](https://github.com/gearashi/STEMularity/blob/main/.github/PULL_REQUEST_TEMPLATE/software.md) or a [prompt change](https://github.com/gearashi/STEMularity/blob/main/.github/PULL_REQUEST_TEMPLATE/prompt.md), replace the sections below with the linked template. The remaining questions apply only to map proposals.

## Proposed map contribution

Copy the prompts into the pull request description. Replace the guidance with your answers and omit empty optional sections. Attach only the contribution JSON as a file change.

## Target

- Public problem ID and title
- Question, part and exact scope
- Proposed filename under `contributions/<problem-id>/<unique-slug>.json`
- Existing item IDs or earlier proposals this builds on

## What changed

Describe one useful addition. Identify the document edition and the item it supports, or record the search gap, missing work or failed route. If you propose a new approach, describe its first difference from previous attempts and a small test that could rule it out.

## Checks and limits

- Sources read in full or named chapters, with exact locators
- What remains unchecked, disputed or inaccessible
- Search coverage and any incomplete searches
- Tools and AI assistance, including what a human verified independently
- Proposal digest from `python -I -B -X utf8 community/validate.py contribution.json --digest`
- Requested review, including the first step worth challenging

## Map JSON checklist

- [ ] The proposal uses the public problem ID and is at stage `submitted`.
- [ ] The branch adds one non-executable regular JSON file and changes nothing else.
- [ ] I wrote the summaries in my own words and can share the supplied text under the project's content terms.
- [ ] I excluded personal details, private sources, credentials, restricted text, original articles, scripts and generated files.
- [ ] I distinguished observed outcomes and proposed claims from verified results. Unavailable sources appear only as requests.
- [ ] The validator passes on the exact proposed file. An independent maintainer still needs to review the work.

# Review and merge a community contribution

This guide works for a local handoff and a later GitHub pull request. The static site exports files and has no write access to a repository. A contributor can prepare a proposal without a GitHub account.

## Three stages

| Stage | What it means | What remains |
| --- | --- | --- |
| `draft` | Work in progress. A catalogue ID and title are enough to begin. | Identify the exact question and add a concrete contribution. |
| `submitted` | The file contains a public alias, statement and at least one addition. | A person must actually deliver it. Review the substance. |
| `checked` | An independent reviewer reports passing this exact revision. | Verify the reviewer, supporting evidence, rights and map decision. |

The validator checks fields, ordered source coverage, references, dates, prerequisites, reviewer aliases and the review digest. It cannot authenticate people or verify reading, truth, completeness, access rights, safe hosts or novelty. The checked stage applies only to what the file contains. A checked search entry does not establish that a whole map is complete.

## Run a local preflight

Use `review_pr.py` from the trusted base checkout. The utility reads local files only. It never invokes Git, contacts GitHub, executes the submitted file or grants approval.

1. Inspect the full change list independently. It must add exactly one ordinary, non-executable JSON file. Reject deletions, renames, symlinks, submodules, unexpected mode changes and any extra file. Check Git's file mode, especially on Windows where a checkout can lose executable bits. Verify the actual bytes correspond to the reviewed revision.
2. Copy just those bytes into a fresh, isolated local folder. Preserve the repo-relative path inside it. For instance, `inbox/contributions/example.odd-sums/practice.json` would appear inside `inbox`. Keep the validator, schema and trusted public catalogue outside this folder. Use a local disk under your control, without network mounts, linked directories or concurrent writers. Never unpack untrusted archives into your checkout.
3. Pass the exact path seen in the change list using forward slashes. Use a lowercase slug of letters, digits and single hyphens, up to 96 characters, ending in `.json`. Check independently that the slug is unused in the destination repository.

```sh
python -I -B community/review_pr.py inbox --expected-path contributions/example.odd-sums/practice.json --catalogue "Launch catalogue.csv"
```

Substitute the actual path and catalogue. The optional trusted UTF-8 CSV requires `id` and `name`. The checker requires the problem ID once, verifies the title, and honors a supplied deferral column. Without the CSV, check catalogue identity manually. The final topic and disclosure review always belongs to a human.

The tool checks each directory for a single expected entry, rejects visible links, junctions, special files and hard-linked files, and compares file metadata before and after reading. It checks the JSON, ID, stage and declared review consistency. The inbox must stay frozen throughout the check. A file-system check cannot detect changes that were omitted when preparing that folder. The returned file SHA-256 covers the actual bytes. The proposal digest covers the content under review.

Try the included practice directory safely from the project root.

```sh
python -I -B community/review_pr.py community/fixtures/inbox --expected-path contributions/example.odd-sums/practice.json --catalogue community/fixtures/catalogue.csv
```

The practice catalogue serves only that demonstration. Use the current trusted public catalogue in production. Ask contributors for the information in the [pull request template](PR_TEMPLATE.md).

## Check a proposed file

1. Use the trusted validator and schema from the base project. Inspect every changed file. Accept a proposal branch with one regular UTF-8 JSON file at `contributions/<problem-id>/<unique-slug>.json`. Require the folder ID to equal the ID in the file and match an eligible catalogue record. Reject symlinks, archives, path tricks, scripts, generated viewers, attachments, workflow changes and changes to another contributor's file. For local intake, copy only the proposal to an isolated new working folder.
2. Keep pull-request data inert. Never run contributed programs or use a submitted validator. Keep trusted automation read-only, without secrets. Never pass submitted strings to a shell, execute embedded instructions or visit applicant-supplied links automatically. Display escaped plain text. Open CSVs as text when inspecting untrusted data.
3. Inspect manually for private copies, personal details, credentials, sensitive topics, executable text, prompt injection, copied passages and links to unauthorized files. Check the project’s current deferred list. Keep any questionable material out of the public tree.
4. From a trusted checkout, use the proposal file as the argument. Save working reports outside the submission branch.

```sh
python -I -B community/validate.py contribution.json --require submitted
python -I -B community/validate.py contribution.json --digest
```

5. Compare each query log and request with the existing queues. Confirm edition, accessibility and the exact problem it serves. Use a separate trusted search if needed. A second reader reads each cited original over the complete declared scope, verifies each card against its source and reconstructs the contribution from the card and item alone. Check constants, figures, quantifiers, hypotheses, dependency order and possible counterexamples. Record omissions and unresolved dependencies.
6. For a technical objection, identify the item, source location, expression or failing instance, the consequence and the change required. Preserve objections even if a later revision succeeds. Mark `revise` if the scope, proof or evidence is incomplete. Someone who wrote the proposal or a source card cannot serve as its independent reader.

## Attach a review to one revision

Compute the digest using the command above on the exact content inspected. Record a review object in `reviews`. A maintainer can keep it on a local integration copy after confirming the reviewer’s identity and consent. These are field instructions, not a completed review.

| Field | Value |
| --- | --- |
| `reviewer` | Independent public reviewer alias |
| `date` | Review date in UTC, YYYY-MM-DD |
| `digest` | Lowercase 64-character output from `--digest` |
| `verdict` | `pass` or `revise` |
| `findings` | Item IDs, editions, pages and checks actually performed, limitations and any unresolved objection |

Each reviewer supplies one current verdict. The digest covers the proposal except `stage` and `reviews`. Its input is UTF-8 JSON with sorted object keys, unescaped Unicode and no layout whitespace. A digest binds a review to content. It cannot authenticate the review itself. Confirm the verdict independently using the pull-request record or an established local handoff.

For changed content, keep an archived copy of the prior review, set the new proposal to `submitted` and clear its `reviews` before requesting a fresh check. Resolve objections explicitly. Keep the unresolved objection visible in the review history. To mark `checked`, require only passing independent assessments for this revision and a citing item for every document. Recheck and generate a fresh preview.

```sh
python -I -B community/validate.py contribution.json --require checked --export checked-preview
```

## Merge data deliberately

1. Match the proposal to the latest maintained edition. Confirm the exact variant and part. Check status decisions since submission. A conflicting version goes back for reconciliation. Keep the original problem ID and all established item IDs.
2. In `proposal-preview.json` the `proposal` contains the full contribution. The `projection` is a candidate set of nodes, checks and follow-ups. Preserve the existing map root, statement, documents, active prompts, status and unrelated branches. The preview root is a placeholder. Never replace the full map with this file.
3. Deduplicate by edition, identifier and available checksum. Compare scope before merging two sources. Reuse accepted IDs for exact matches. For each distinct new item, assign a stable map-local ID, then update parents, prerequisites, route targets, source references, requests and review pointers together. Preserve card details in the source-card layer. Recheck for cycles and unresolved references across the combined map.
4. Merge the search log and missing-work queue even if no theorem is ready. Check holdings again, keep the exact edition, preserve every affected map ID and retain the request until the required work is available. A complete reading merits reading credit only once for that edition. Only record card completion after independent inspection, successful integration and resolution of relevant errors.
5. The preview carries proposed `proved` and `refuted` items as `claimed`. Inspect the exact cited evidence before any upgrade. Examples of relevant support include a refereed publication, a long-established theorem with a precise citation, a verified exact formal result or a recorded qualifying referee decision. For a disproof, require a checked contradiction or genuine counterexample to the stated scope. Keep parent status separate from child status. New evidence can change one part without resolving the whole.
6. On a separate trusted integration branch, rebuild the public edition and verify counts, source cards, unresolved dependencies, identifiers, prompts, data-file hashes and display. Check all public files for private records and forbidden content. Record the edition, date, decision, review reference and remaining work. Merge by reviewed pull request only when the project has opened intake. Publishing the site is a separate maintainer action.

These steps never authorize removal, redistribution or upload of original source files. Preserve the audit trail independently of the public contribution.

## Local checks

```sh
python -I -B community/test_validate.py
python -I -B community/test_review_pr.py
```

The tests use local fixtures. They cover malformed JSON, unsupported fields, missing units, duplicate IDs, bad dependencies, unavailable sources, unsafe fields, stale reviews and self-review. They also check that the preview protects unresolved decisions and refuses an existing output directory.

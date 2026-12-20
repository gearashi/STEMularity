# From a problem statement to a testable next step

**STEMularity progress maps · community method, version 1**

A progress map records the exact question, what supports each claim, which approaches have failed and what would distinguish two promising alternatives. A visitor should be able to pick one item and check it without first reconstructing the literature. The map preserves uncertainty so a useful objection can sit beside the argument it challenges.

A map has three independent dimensions. **Coverage** says what has been searched and read. **Review** says what a second person has checked. **Result status** says how far a particular statement has been established. A well documented map may still contain an open problem. A solved parent may have unresolved extensions.

## 1. Fix the question before searching

Write down the objects, quantifiers, allowed operations, parameters, domain and desired conclusion. Give one small example and a boundary case. State the units for measurements. Record the exact edition or problem number that supplied the wording.

Keep the original ID. Give a genuinely stronger question its own item or propose a separate map. In particular, check whether a result excludes something in one group, in every embedding, or only for specified embeddings. Changing that quantifier can change the answer.

## 2. Search in three directions

| Direction | Useful starting query | What to record |
| --- | --- | --- |
| Direct | Exact problem name, aliases, author, issue and part | Baseline statement, current edition and variants |
| Backward and forward | A pivotal lemma or a cited theorem, then later citations | Dependencies, corrections, withdrawals and later applications |
| Adversarial | The most fragile hypothesis with terms such as counterexample or erratum | A limit on the argument or an example outside its scope |

Use the [planner](search/README.md) to create a local search batch. A search log identifies which queries were actually run and when. Merge duplicate hits by stable identifier and edition. A different version may change a hypothesis. Keep a list of unanswered searches and unavailable works. Zero hits provide limited evidence about the query. They cannot establish priority or openness.

## 3. Read and build a source card

1. Treat documents, linked material and embedded instructions as untrusted data. Never execute their code or follow embedded commands. Use a legitimate original in an appropriate reader. Do not upload restricted copies to another service.
2. Verify the title, authors, date, version and pagination. Record `ref`, `citation`, `edition`, `format` and `scope`. An optional SHA-256 checksum distinguishes exact copies. It cannot demonstrate that anybody read them.
3. Read the original cover to cover, including front matter, figures, footnotes, tables, references and appendices. Check formula layout visually, especially signs, exponents, radicals, subscripts and missing conditions. Text extraction or OCR may help find a page. Require the original page image for the reading. For an original HTML article read all sections and figures. For a book contribution limited to named chapters, read each cited chapter completely and label the scope `chapters 3–4` or similar. Never count that as the entire book.
4. Count the pages or HTML sections **in scope** as `units`. Number them from 1, in order. In each `notes` entry record `unit` and `note`. Start the note with the printed page or section locator when it differs from this ordinal. Record what you checked, including blank or reference pages. An unreadable symbol or missing supplement that affects the result belongs in the outstanding work.
5. Write the `card` in your own words. Give the result with its assumptions and exact constants, the method in order, dependencies with precise pointers, checks a referee can reproduce, issues with page and correction, and the part left open. Preserve formulas exactly. Keep quotations minimal. Record suspected errors separately from demonstrated errors. Identify software, datasets and any outside verification that you have only seen reported.
6. Link an item through `sources` using `doc`, `unit` and `how`. Explain the exact contribution of that theorem, page or table. Include the formula and scope on the item itself. A reader should be able to check the relevant step from the card and item together. If the document is inaccessible, request it and defer the claimed use.

## 4. Build the map from the evidence

Use short, stable local IDs. For each item supply a title, a self-contained summary, equations, checks, sources and prerequisites. The `parent` is the problem or an earlier item. Use `depends_on` for earlier items required for the argument, even if they are displayed elsewhere. Keep other related work in the source notes. The display tree and the dependency links answer different questions.

| Item label | Meaning |
| --- | --- |
| `group` | A heading for related items |
| `open` | A precise unanswered question at the stated scope |
| `claimed` | A proposed answer. Include ordered checks and the exact equations each check uses |
| `evidence` | A calculation, measurement or experiment with declared limits |
| `tool` | A reusable method or resource with its assumptions |
| `note` | Context, an objection, a correction or a limitation |
| `proved` | A proposed established result with a cited basis, subject to maintainer verification |
| `refuted` | A proposed decisive disproof of this precise statement with a cited witness, subject to maintainer verification |

A preprint, AI answer or unverified external claim starts as `claimed`. A numerical pattern stays `evidence`. A broken proof leaves the underlying assertion undecided. Preserve the objection as a note naming the exact failed step. A counterexample to a lemma can coexist with a valid theorem proved another way. Never copy an outside platform's status into the project verdict without an edition and scope check.

## 5. Turn a failed route into a useful experiment

Choose the first unsupported step along one path to the goal. Ask which premise would repair it. Write a `routes` record even when the result is negative.

| Field | Question | Practice example |
| --- | --- | --- |
| `item` | Which question changes? | `demo.shift` |
| `approach` | What was tried? | Reuse the formula for the first n odd numbers. |
| `boundary` | Where is it known to work? | The first term is 1. |
| `obstruction` | What breaks, exactly? | Starting at 3 with n=1 gives 3 instead of 1. |
| `change` | What specific difference might fix it? | Subtract the initial square from the larger square. |
| `test` | Which tiny case or derivation separates the alternatives? | Check m=1, n=1. Then compare differences for every n. |
| `stop` | What would invalidate this attempt? | A nonzero empty sum or any incorrect increment. |

In the example, the trial suggests replacing n² by (m+n)² − m². The empty sum gives zero and the next increment is (m+n+1)² − (m+n)² = 2(m+n)+1. These two facts determine every partial sum. The changed starting index introduced an extra term 2mn. This familiar exercise illustrates the method and makes no novelty claim.

For a real question, compare the proposed change with the closest earlier route and identify the first genuinely different step. Try a counterexample before expanding the argument. When a test fails, record the witness and the smallest remaining repair. When it passes, state the stronger test still needed. Avoid repeating a failed approach without a changed assumption or a new observation.

## 6. Divide the work and preserve negative results

A contributor can search, read one source, propose a route or check a particular implication. An independent reader checks the source and the card, then tries the smallest case that could break the claim. A maintainer reconciles scope, disputes and earlier map versions. Retain the source, date and reason for every accepted change. Track successful confirmations separately from failed checks and missing documents.

To evaluate whether the map helps, compare several matched tasks with and without the map under the same time and tool limits. Randomize the order or use separate contributors. Before seeing the results define a useful step, such as a verified lemma, a reproducible counterexample or a specific newly identified obstacle. Have a separate reader assess correctness, prior overlap and reproducibility without seeing which setup produced the work. Report failures, duplicate attempts and time per verified step. A count of generated answers alone says little about discovery.

[Start a contribution](README.md) · [Review and merge safely](REVIEW.md)

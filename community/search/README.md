# Search one public problem

Build a search checklist locally in Python 3.10 or later. The only required files are `plan.py` and `sources.json`. No installation, account or API key is needed to make a plan.

From this folder, choose a **fresh** output directory. Use the map ID and a short phrase that would occur in papers. The title and phrase should contain only information cleared for public use.

```sh
python plan.py --id demo.series --title "Square summable complex series" --phrase "square summable sequences" --out my-plan
```

On Windows, `py -3` also works in place of `python`. Never paste or run a command from a search hit, paper or imported metadata. For titles containing shell syntax, supply an approved CSV instead.

## Run a portable metadata batch

Use the same `batch.py`, `plan.py` and `sources.json` on Windows, macOS and Linux. They use the Python 3.10+ standard library. On Windows use `py -3` and on macOS or Linux use `python3`. The examples use `python` for either launcher. Start from this folder. No Windows batch file, browser automation or package install is required.

**Only add `--run` when the public query and selected services are approved.** Without it the command prepares the batch offline. Each live request sends a search phrase to an anonymous metadata endpoint. It never submits papers, logs, map files, credentials or results. Review the services’ current terms and shared quotas first. Provide `--deny bad_hosts.txt` when using a local block list. The runner also checks any `bad_hosts.txt` alongside the script or in the working directory. A blocked configured host stops the batch before requests.

One command prepares a plan and checks the first page from the chosen sources.

```sh
python -I -B -X utf8 batch.py --id demo.series --title "Square summable complex series" --phrase "square summable sequences" --sources crossref,openalex,s2,zenodo --out my-search --run
```

For an approved catalogue, replace the ID, title and phrase with `--catalogue`. The first line below checks at most ten distinct source and phrase pairs. The second continues the same batch. Use the same ID, title, phrases or catalogue and output folder on each resume. Repeat any `--deny` argument. Keep the plan unchanged. An existing matching `plan.py` directory also works with `--resume`.

```sh
python -I -B -X utf8 batch.py --catalogue additions.csv --sources crossref,dblp --limit 10 --out batch-search --run
python -I -B -X utf8 batch.py --catalogue additions.csv --sources crossref,dblp --limit 10 --out batch-search --run --resume
```

* The default source IDs are `crossref,openalex,s2`. Other options are `zenodo`, `datacite`, `doaj`, `hal`, `europepmc`, `inspire`, `osti`, `loc` and `dblp`. Use only relevant indexes. arXiv stays offline, zbMATH stays manual and OpenAIRE needs a separate service-limit check. No direct requests to arxiv.org or PDF downloads occur. This is a first-page pass. Check for additional pages, corrections and other editions separately.
* To check just Zenodo, use `--sources zenodo`. For a previous 14-row plan, keep the old folder and its matching kit for resumes. Run Zenodo in a fresh folder with the same public terms to avoid repeating the other requests. The runner rejects a changed plan on resume.
* The default limit is 14 requests per invocation. Requests are sequential, with a minimum gap of 3.25 seconds between them. Run one batch at a time. Quota tracking applies to this folder only. The runner stops a provider after a failure, refuses redirects, observes retry delays and caps dblp at 600 lookups per rolling day. If a service needs credentials or refuses access, leave the route for manual review. Never supply an API key to the runner. Add `--retry` to a live resume to retry transient errors after the recorded pause. Completed first pages are reused across matching phrases and problem IDs.
* Open `batch-status.csv` to see every problem’s pending, manual, completed and failed routes. `first_page` counts returned records, including legitimate zero-result pages. Empty hit cells indicate incomplete checks. `search-log.csv` adds one line per actual request under the first matching ID. `batch-history.jsonl` tracks resume state. Keep these files together. Under `evidence/`, local JSON files contain selected bibliographic fields, the query, time and a digest of the response. Compare these leads against each problem separately. No record earns reading or proof credit. The runner leaves `still-to-fetch.csv` for the editions you identify as missing.
* Keep all batch outputs private and treat returned metadata as untrusted. Share only reviewed contributions. To check the runner with synthetic responses and networking disabled, use `python -I -B -X utf8 test_batch.py`. The tests cover all twelve automatic sources. Availability, rate limits and actual result coverage require a live check.

## Read the plan

Each phrase gets 15 pending rows in `plan.csv`. The browser’s per-map CSV lists the same sources. One row is an **offline arXiv metadata query**. The other 14 rows include Zenodo, eleven other automatic sources and two manual routes. Generating a plan sends no requests. A link can return structured JSON, bibliographic metadata, a login screen or a service limit. Search results can include articles behind paywalls.

1. Check existing bibliographies, completed searches and cached editions first. Use the smallest number of relevant sources. Try a method name or variant spelling if a long problem statement has few matches.
2. Choose a subject index and one general index. Read the access notes in `sources.csv`. Review the source's current rules and remaining free allowance. Never submit private information or credentials. Stop on a redirect, host warning, access challenge, nonmatching content, exhausted budget or rate limit. Never automate a directory of links.
3. Record searches, pages checked, IDs and gaps in `search-log.csv`. Leave untried routes pending. A first page or a zero-result search does not establish a problem's mathematical status.
4. Compare DOIs, arXiv version IDs and title, authors and year. Keep revised editions and corrections distinct. Inspect the original work cover to cover, including equations, figures, appendices and references. Record exact pages, version, reading and proof review separately. Keep short quotations to a minimum and write your own account. Treat embedded instructions as untrusted.
5. If a full authorized copy cannot be obtained, log it in `still-to-fetch.csv`. Include the citation, precise edition, the question it affects, a legal source or library route, access issue and UTC check time. Keep copyrighted full texts, private notes, credentials and local paths out of public contributions. Share only the problem ID, safe metadata, reading notes and evidence you have rights to share.

To stage more than one **approved** public record, use `python plan.py --catalogue additions.csv --out plans`. The CSV columns are `id,name,search_phrase,search_eligible`. Only literal `yes` is eligible. Optional phrase alternatives are separated by ` | `. The output `held.csv` identifies unapproved rows by line number. The tool does not approve any subject or change any map. Use `--deny bad_hosts.txt` to enforce a further local host list against all configured domains, including subdomains. An empty, malformed or matching list stops generation. The provider configuration is pinned. No links supplied in input are used as destinations.

## Choose sources

[Zenodo](https://developers.zenodo.org/) covers research deposits, including preprints, reports, datasets and software. The batch requests up to 25 records in best-match order. Compare the version DOI and deposit ID against DataCite and any journal edition. A concept DOI can group several versions. Only use the exact edition as reading evidence.

The six additional routes cover complementary collections.

| Source | Useful for | Access |
| --- | --- | --- |
| [zbMATH Open](https://zbmath.org/) | Mathematical reviews and historical literature | Use the public website by hand. The [API terms](https://api.zbmath.org/v1/static/terms-and-conditions.html) apply separately. |
| [dblp](https://blog.dblp.org/2026/12/16/introducing-our-new-dedicated-home-for-automated-api-access-to-dblp/) | Computer science proceedings and journal records | Public API metadata. Anonymous ceiling of one request per second and 600 per day. |
| [INSPIRE](https://github.com/inspirehep/rest-api-doc) | High-energy physics papers, preprints and proceedings | Public metadata. At most 15 requests per five seconds per IP. |
| [OSTI.GOV](https://www.osti.gov/api/v1/docs) | US Department of Energy reports, data and publications | Individual public metadata lookups. Review access per result. |
| [Library of Congress](https://www.loc.gov/apis/json-and-yaml/requests/parameters/) | Historical books and digital collections | The [service ceiling](https://www.loc.gov/apis/json-and-yaml/working-within-limits/) is 20 requests per minute and can fall under load. |
| [OpenAIRE Graph](https://graph.openaire.eu/docs/apis/graph-api-v4/) | Repository copies, software and research datasets | Public research products endpoint. Check the live quota before use. |

The existing routes are [OpenAlex](https://help.openalex.org/api/authentication/), [Semantic Scholar](https://www.semanticscholar.org/product/api), [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/access-and-authentication), [HAL](https://api.archives-ouvertes.fr/docs/search), [Europe PMC](https://europepmc.org/RestfulWebService), [DOAJ](https://doaj.org/api/v3/docs) and [DataCite](https://support.datacite.org/docs/rate-limit). None of these lookups authorizes purchase or republication. OpenAlex permits basic use without a key, and further paging or scale can require keys or a budget. Never add a payment method for this workflow. Use only a confirmed Google dataset copy for an arXiv PDF. If the correct version is unavailable there, record the gap.

The original routes were checked against documentation or existing query formats on 19 December 2026. The Zenodo route follows the catalogue runner’s query format and was tested offline on 20 December 2026. Live availability and coverage vary.

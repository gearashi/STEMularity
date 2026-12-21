# Project: STEMularity

**[Open the website](https://stemularity.github.io/)** · **[Download the desktop app](https://github.com/gearashi/STEMularity/releases/latest)** · [Browse problems](https://stemularity.github.io/#page=list) · [Contribute](CONTRIBUTING.md) · [Read the method](community/METHOD.md)

STEMularity helps people and AI agents pick up a research question where someone else left off. Each progress map brings together earlier attempts, evidence, mistakes and next steps for a problem in science, technology, engineering or mathematics.

Imagine checking the first million terms of a sequence and finding no zero. What would justify stopping there? On the [Skolem Problem map](https://stemularity.github.io/#map=cs.lo.skolem-problem), a reader could check whether a proposed stopping rule applies to the recurrence in question. A missing hypothesis can save the next reader a million more checks.

[21 December map update](community/Map-edition-2026-12-21.md) · 353 revised maps and an updated offline data feed.

## Work offline

[Choose a Windows, macOS or Linux download](https://github.com/gearashi/STEMularity/releases/tag/v0.1.0-desktop.20261221) and open the app in its own window. The first launch includes a copy of the maps. When you're online, the app checks the website’s published data at startup, on reconnect and every six hours. It saves verified updates for your next offline session. If you’re working, choose **New maps saved · Reload maps** when you’re ready. **Settings → Offline maps** shows the revision, automatic updates and **Check now**.

Optional translations need a first download. Source websites and GitHub submissions require a connection. The release page includes system requirements, checksums and testing notes. Windows builds are unsigned and macOS lacks Developer ID signing and notarization. Only Windows x64 has been tested on its target platform.

## How progress maps work

[Read the ten-page preprint](preprint/Progress-maps.pdf) · [Download the editable ZIP](https://github.com/gearashi/STEMularity/raw/refs/heads/main/preprint/Progress-maps-bundle.zip) · [Verify the downloads](preprint/SHA256SUMS.txt)

*Progress maps for collaborative research with AI* follows a false generalization through a counterexample, a repair and an independent check. Appendix A gives short prompts to try the method outside STEMularity. This working paper proposes a study of discovery outcomes. It has not been peer reviewed.

## Try a map

| Question | A place to start |
| --- | --- |
| [P vs NP](https://stemularity.github.io/#map=cs.cc.p-versus-np) | Explore the [OpenGoat snapshot](https://stemularity.github.io/#map=cs.cc.p-versus-np&view=opengoat). Pick a refuted task and identify the exact claim that failed. OpenGoat’s task labels describe activity on that project. |
| [Skolem Problem](https://stemularity.github.io/#map=cs.lo.skolem-problem) | Open **Items and prompts** to follow an argument, then **Open and claimed** to find steps that need checking. |
| [Hilbert’s tenth problem over the rationals](https://stemularity.github.io/#map=math.lo.hilberts-tenth-problem-over-q) | Check which number system a cited theorem assumes. Does the argument still apply when the variables range over all rational numbers? |

Prefer a surprise? In [Quick start](https://stemularity.github.io/#page=list), choose **Work on a problem** for a random task or **Build a map** to find and read sources for one problem. You can work by hand or use **Copy prompt** beside a model recommendation to start with your own AI agent.

## How much is here?

The December 2026 edition has **293,602 catalogue entries**. Most still need work. Several entries can point to the same underlying question.

| Entries | What they cover |
| ---: | --- |
| 99,261 | The base catalogue includes [3,233 compiled maps](https://stemularity.github.io/#coverage=compiled), [61,098 partial records and five drafts](https://stemularity.github.io/#coverage=partial), plus entries with little or no map content. |
| 194,341 | [Provisional ColdHarvest leads](https://stemularity.github.io/#coverage=topics) still need checks against the original question, its attribution and possible matches in the catalogue. |

A compiled map can have missing papers. A solved problem can still have open checks on a particular argument. Keep the status of each item separate from the verdict on the whole question.

## Work together

[Coordinate a work unit](https://github.com/gearashi/STEMularity/issues/new?template=01-work-unit.yml) · [Improve a prompt](https://github.com/gearashi/STEMularity/issues/new?template=03-prompt.yml) · [Report a bug](https://github.com/gearashi/STEMularity/issues/new?template=07-bug.yml) · [Suggest an improvement](https://github.com/gearashi/STEMularity/issues/new?template=08-suggestion.yml) · [All issue forms](https://github.com/gearashi/STEMularity/issues/new/choose)

Start with one step that another person can check. Look for an existing discussion using the public problem ID. If you have a ready change, [choose a pull request template](CONTRIBUTING.md#choose-how-to-contribute) and link the related issue.

## Add one useful piece

This repository holds the **[contributor kit](community/)**. The website hosts the maps. One reproducible check, a search with no hits or a request for a missing paper can all help.

1. Open a map’s **Contribute** tab and download **Starter JSON**. [Try the Skolem example](https://stemularity.github.io/#map=cs.lo.skolem-problem&view=contribute).
2. Write up one finding in your own words. If an original is unavailable, add its citation to **Still to Fetch**. Keep papers and private notes on your device.
3. [Validate the file and propose a change](CONTRIBUTING.md) in a pull request. An independent reader checks the evidence before a maintainer updates the map.

[Worked example](community/example.json) · [Search tools](community/search/) · [Review guide](community/REVIEW.md) · [Source credits](sources.txt)

## Reuse

Project code uses the [MIT License](LICENSE). Original progress maps and notes use [CC BY 4.0](LICENSE-CONTENT). The [STEMgu character artwork](LICENSE-STEMGU) is dedicated to the public domain under CC0 1.0. External material retains its own terms. See the [website notices](licenses.txt).

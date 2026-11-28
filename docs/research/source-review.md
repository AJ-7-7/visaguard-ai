# Official source review

Review date: **November 27, 2026** (user's America/New_York date). This is a curated educational snapshot, not a live policy feed or legal review. The machine-readable inventory is [policies.json](../../knowledge/sources/policies.json). All summaries are original paraphrases.

## Verification method and evidence

| Source | Evidence reviewed | Status and limits |
|---|---|---|
| [Visa expiration and stay](https://travel.state.gov/content/travel/en/us-visas/visa-information-resources/visa-expiration-date.html) | Direct official HTML, including admission and duration-of-stay section | Verified page contents; no publication date shown |
| [Visitor Visa](https://travel.state.gov/content/travel/en/us-visas/tourism-visit/visitor.html) | Direct official HTML, allowed activities and restrictions | Verified; guidance is general and non-exhaustive |
| [I-94/I-95 FAQ](https://i94.cbp.dhs.gov/help) | Search-index text attributed to the official URL | Partial; direct page extraction produced only a JavaScript shell |
| [USCIS I-539 instructions](https://www.uscis.gov/sites/default/files/document/forms/i-539instr.pdf) | Official indexed PDF passages, edition 08/28/24 | Partial; direct PDF and USCIS extension/change pages returned HTTP 403; edition requires rechecking before filing |
| [Countries Subject to Visa Bonds](https://travel.state.gov/en/newsroom/visas/2026/countries-subject-to-visa-bonds.html) | Direct official HTML, published October 2, 2026 | Verified; country list and conditions can change |
| [Traveler Compliance FAQ](https://www.help.cbp.gov/s/article/Article-1357?language=en_US) | Official indexed article text | Partial; direct page rendered a CSS error |
| [I-94 departure recording](https://www.help.cbp.gov/s/article/Article-1330?language=en_US) | Official indexed article text | Partial; direct help-page rendering unavailable |
| [Visa Bond Program final rule](https://www.govinfo.gov/content/pkg/FR-2026-08-03/html/2026-15726.htm) | Direct official GovInfo HTML, 91 FR 48757–48766, document 2026-15726 | Verified; effective August 3, 2026 |

No commercial blog, social-media post or model memory was used as policy authority. Search engines returned some third-party mirrors; those were not accepted as verified source material.

## Findings that affect implementation

- Never derive the authorized admission end date from visa expiry. Never infer that a combined visa proves a combined admission class. The program should use an explicitly confirmed applicable official record.
- The bond policy changed from the earlier pilot. The current State page lists **$10,000, $15,000 and $20,000** and commercial-air entry/exit requirements. Do not copy historical $5,000 tiers or the original three-airport restriction into the product.
- Bond refunds and breach findings depend on conditions and official records. An application countdown or self-reported departure cannot establish a refund entitlement.
- CBP already supplies admission retrieval and limited traveler-compliance functions. The I-94 FAQ describes View Compliance for specified visa-waiver categories; do not promise that function or CBP reminders to ordinary B-1/B-2 travelers.
- The FAQ's introductory and detailed lists of supported visa-waiver subcategories differ slightly. Avoid resolving that discrepancy into a product claim; link users to the current official service.
- Extensions and changes of status have case-specific consequences. The prototype should block ambiguous cases, retain no legal-status prediction, and require official verification before a new deadline is activated.
- Public retrieval links are not APIs. VisaGuard must not collect login credentials, scrape records, or perform visa-number-only tracking. Required personal retrieval information belongs on the official service only.

## Historical statistics for the academic pitch

The final rule cites **269,382 FY2024 total overstay events** for B-1/B-2 air/sea visitors, excluding Canada, Mexico and Visa Waiver Program participants. This includes departed-late and suspected still-in-country cases. It is a historical event count, not a current population estimate or a count of accidental, preventable cases. [Official citation](https://www.govinfo.gov/content/pkg/FR-2026-08-03/html/2026-15726.htm).

The underlying [DHS report collection](https://www.dhs.gov/publication/entryexit-overstay-report) and FY2024 PDF returned HTTP 403 in this review. Therefore the project must describe the statistic as cited by the State Department from DHS, rather than claiming direct inspection of the DHS report. No percentage or denominator should be invented. A later fiscal-year report may exist; FY2024 is not claimed as the latest release.

The professor's 30-day/36-day/$10,000 story is an **unverified motivating anecdote**, not evidence of a particular bond determination. Do not calculate an expected financial saving or prevented-overstay rate from it.

## Review and change-control process

1. Review bond and admission policy before a public demonstration; review all entries at least monthly.
2. After 30 days, label the snapshot stale until a reviewer checks the official sources again. A recent retrieval date does not guarantee legal completeness.
3. Reopen the official URL, identify publication/effective dates separately from retrieval dates, compare to the previous version, and record any access failures.
4. For inaccessible pages, retain the **partial** status and disclose the limitation. Never turn a search snippet into a full current-policy verification claim.
5. Have a qualified reviewer examine substantive policy changes before enabling them for real-data use. Do not automatically publish model-generated legal interpretations.
6. Update the JSON version and documentation, run knowledge-source validation tests, then create a reviewed Git checkpoint.

`verified` means the cited official page body was accessible and reviewed during this session. It does not mean government endorsement, independent legal validation, or verification of any traveler's record. `partial` means only official indexed excerpts were accessible. A missing `publication_date` is deliberately null, not guessed from a crawler timestamp.

## November 28, 2026 presentation recheck

Reopened the official State visa-expiration, visitor-visa and October 2 visa-bond pages and the August 3 GovInfo final rule. The existing visa/admission distinction, visitor-activity limits, bond conditions and scoped historical figure remain supported; no substantive corpus change was made. Accessible entries now record November 28. I-94 still exposed only a JavaScript shell, USCIS I-539 returned 403, and both CBP help pages showed CSS errors. Their partial status and November 27 review dates remain unchanged; this is not fresh full-body verification. Recheck those pages manually before presenting detailed filing/compliance guidance.

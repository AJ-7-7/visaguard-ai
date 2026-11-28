# Third-party processing — Phase 3

| Service | Implemented use | Observed boundary |
| --- | --- | --- |
| Gemini | Official SDK explanation of curated public facts | Metadata verified, generation untested; eligibility flags false. No raw questions, traveler context or documents. Free-service terms apply to public inputs/outputs. |
| Resend | Authorized verified email, HTML/text and authenticated status reads | Sending-only key recognized; sender missing; no send. Provider records/delivered copies outside app erasure. |
| SMS providers | Preserved future adapters and offline tests | Disabled this release, including status/probe requests. No live SMS capability or fallback. |
| PostgreSQL/Supabase | Prepared encrypted temporary persistence | Both URLs missing; deployment/roles/TLS/backup isolation unverified. |
| Streamlit | Local interface and private session | Local tested; cloud not deployed. Host administrators may access memory. |
| GitHub Actions | Quality and reminder workflows prepared | No remote run; no contacts in artifacts; schedule not guaranteed. |
| Government sites | Official links and public source corpus | No government credentials or personal-record retrieval/scraping. |
| Calendars | Optional ICS export | Copies require separate user deletion. |
| Google Sites/PatriotAI | Presentation and public-knowledge configuration package | Not published/configured in authenticated accounts. |
| Package/advisory services | Dependency installation/audit | Package names/versions, no traveler data. |

An explicitly authorized developer email test temporarily holds the inbox in memory and clears local state on exit. It does not erase the provider's copy. No real messages or generation requests were performed here.

Review actual account permissions, terms, costs, subprocessors and retention before live use. No vendor zero-retention guarantee, DPA, independent security audit or production certification is asserted. [Dated official references](docs/research/providers-phase3.md).

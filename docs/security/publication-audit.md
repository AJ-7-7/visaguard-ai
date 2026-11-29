# Version 0.5.1 publication audit

## Post-deployment update — November 28, 2026

The owner authorized the post-deployment corrections. Commit `6bef312` is published on existing `main`, retaining the owner's preceding `d69d4b8` dev-container commit and all public history. Anonymous GitHub access confirms the repository is public and the commit is current. No original development history was pushed or rewritten.

The full four-commit public history was rescanned, including exact local credential values in memory and extracted PDF text. No credential, genuine collected contact, forbidden runtime file or populated secret was identified. The only non-reserved address matches are two occurrences of Resend's documented sample sender and one intentionally malformed header-injection test fixture in `tests/unit/test_phase2_scheduling_phone.py`. That exact fixture was explicitly classified before pushing; an initial approval-review rejection for its unclassified state was resolved by examining its source context. No secret values or genuine contact values were printed. Historical image blobs are unchanged from the OCR review below.

`.env`, nested populated Streamlit secrets and private grant/runtime files remain ignored and untracked; `.env` content is unchanged. Current regression is **334 passing tests, 94.37% business statement coverage**, with Ruff, consistency, secret scan and runtime/development vulnerability audits passing. Desktop and mobile/iframe acceptance pass against the actual local public entry.

The updated public entry keeps ordinary messaging blocked. The superseding owner request permits only the separately configured, expiring operator email grant described in the [current Cloud guide](../deployment/streamlit-cloud.md). Current publication/deployment status is in the [delivery report](../../FINAL_DELIVERY_REPORT.md). The initial audit below is historical; its no-cloud-email and hosting-pending statements describe that earlier snapshot.

## Initial publication audit (historical)

November 28, 2026. Academic prototype deployment is approved. The owner explicitly authorized creating and publishing the public personal repository; source publication succeeded at [AJ-7-7/visaguard-ai](https://github.com/AJ-7-7/visaguard-ai), branch `main`. No feature code, provider or architecture changed during this audit.

## Publication decision

The original development history must not be pushed. One institutional instructor email appeared in five academic/assignment documents and historical revisions. The current documents replace it with a private-contact instruction. Original commits and files were preserved; no history was rewritten and no existing file was deleted.

A separate sanitized source checkout is prepared locally at `.runtime/publication-0.5.1`, with a fresh `main` publication branch and reserved example author identity. It contains the reviewed source, tests, synthetic assets and documentation, without the original `.git` directory, local `.env`, populated secrets, runtime files or personal contact history. This is the source published to the authorized GitHub repository named `visaguard-ai`. Origin points to `https://github.com/AJ-7-7/visaguard-ai.git` in this separate checkout only. Anonymous API access, public visibility, requested description, default `main` branch and the initial pushed commit were verified. This is source publication, not application deployment.

## Checks and evidence

| Area | Finding |
| --- | --- |
| Local configuration | `.env` is ignored and untracked. Root/nested populated Streamlit secrets, runtime data, database files/sidecars, private keys and IDE/agent configuration are ignored. Safe `.env.example`, `.streamlit/config.toml` and `deployment/secrets.example.toml` remain tracked. |
| Original history | Audited all 12 reachable commits and 488 unique blobs at starting checkpoint `eb4a81d`. No local credential value or credential detector finding survived review. One historical detector match was the harmless label/value of a prior scan result. The institutional email is a confirmed publication blocker for that original history. |
| Binary artifacts | Extracted all three PDFs; each is an explicitly fictional worksheet without government identifiers. Locally OCR-checked all 128 distinct historical PNG blobs and inspected metadata. No secret or genuine collected contact was identified in the images. |
| Contact examples | Remaining address strings are reserved example/invalid test values or the documented provider test sender. Phone values are reserved fictional numbers, library metadata examples or hardcoded browser-test inputs. Two historical image detections match the same browser-test input exactly; these are not collected traveler contacts. Example-number provenance does not establish whether every internationally valid example is unassigned. |
| Public entry | `cloud_app.py` pins the public lock in Python. Copied environment/secrets cannot disable it. Public mode skips `.env`; private email UI and provider send gates reject live messaging. Developer scripts remain generic source for local tests, never public entry points. |
| SMS | Release constant remains false. UI, service, worker and adapter tests enforce disablement, including manipulated flags. |
| Regression | 300 tests pass on Windows Python 3.13 and all 300 pass again in a fresh Python 3.13 Linux container with pinned dependencies installed from the sanitized source. Ruff lint/format and dependency consistency pass. No live email or AI generation was requested by this audit. |
| Dependency resolution | All 62 runtime pins resolve unchanged for CPython 3.13 / Linux manylinux 2.28 using wheels only. Fresh runtime/development vulnerability checks report no known vulnerabilities. |
| Documentation | Current evidence distinguishes real local countdown/Gemini/authorized one-off email, calendar previews, separate classroom simulation, disabled public messaging/SMS, and pending hosting/persistent scheduling. Legacy academic/demo material is marked historical and linked to current instructions. |

Detection and OCR are evidence-based checks, not an independent guarantee that arbitrary data can never escape automated inspection. The application accepts only fictional admission information in public use. No production safety, continuous-delivery or government-verification claim is made.

## Authorized publication procedure

1. Authorization received: create a public `visaguard-ai` repository under the existing authenticated personal account. Completed using local Git Credential Manager authentication for `AJ-7-7`; no credential values were printed.
2. Recheck the snapshot's clean status and credential/contact audit. Inspect the destination's branches before pushing. If it already contains history, preserve it and resolve the publishing approach without force-pushing.
3. Configure `origin` in the separate publication checkout only. Push its reviewed `main` branch normally. Never push from the original development checkout, use `--mirror`, or force-push.
4. Confirm the published commit and branch. The initial reviewed snapshot `f81283a` was pushed successfully to `main`; subsequent documentation-only commits record publication. Deployment remains pending.

## Streamlit steps after publication

1. In Community Cloud, create an app from the authorized `visaguard-ai` repository, published `main` branch and **`cloud_app.py`**. Never select private `app.py` or any developer script.
2. In Advanced settings select **Python 3.13**. The root pinned `requirements.txt` supplies runtime dependencies.
3. Paste [deployment/secrets.example.toml](../../deployment/secrets.example.toml) into the private Secrets editor. Replace `PUBLIC_APP_BASE_URL` with the chosen `https://YOUR-APP.streamlit.app` origin. Do not upload `.env` or put secrets into GitHub source files.
4. Keep private email, live notifications, spending, scheduling and SMS flags false. Do not copy Resend keys, recipient hashes or database credentials into this public preview. Optional Gemini needs a privately supplied key and the three eligibility/terms/public-audience flags approved for this deployment; otherwise use the cited local fallback.
5. Review the host's effective security/telemetry controls; Community Cloud documents overrides of local XSRF and usage-statistics settings. The public entry remains fictional-only and messaging-disabled.
6. Deploy and run the HTTPS, session-isolation, mobile, navigation and deletion smoke checks in [the deployment guide](../deployment/streamlit-cloud.md). Test actual public Gemini only after its approval. Embed the verified URL with `?embed=true` in Google Sites and test both the published iframe and direct-app link.
7. Keep continuous reminders inactive. A successful one-off email does not validate encrypted PostgreSQL, independent key lifecycle, retention or a running worker.

Official references checked November 28, 2026: [Community Cloud deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy), [dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), [platform limitations](https://docs.streamlit.io/deploy/streamlit-community-cloud/status). Actual Streamlit/Google Sites deployment and HTTPS acceptance remain pending.

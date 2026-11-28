# Public knowledge and Gemini

The original curated source inventory remains in `knowledge/sources/policies.json`: official HTTPS URLs, applicability, summaries, limitations, review dates and review status. URL hosts are allowlisted. Missing support produces an uncertainty response; source snapshots older than 30 days cannot be used for live generation.

The user's question stays local. English keyword retrieval selects up to two relevant entries and rejects obvious identifiers/injection or legal-adjudication requests. Topic chips provide consistent public questions. The outbound Gemini request is rebuilt from the selected repository entries; even an identifier missed by local screening is not copied into the request. No document, date, private profile, contact, raw query or prior chat history is transmitted.

The official `google-genai` SDK uses a configurable explicit model, 15-second timeout, one attempt, disabled continuation and bounded output. A process-wide limiter permits five requests/minute. Free-tier and audience-term flags must be explicitly configured before generation. Metadata connectivity does not prove a free billing tier.

Responses must match the local schema, contain only retrieved source IDs and omit supplied-prohibited URLs/date claims/legal verdict patterns. The UI builds citation links from trusted local metadata, never model text. Pattern validation is defense in depth, not proof of semantic correctness in every language. Fallback covers timeout, unavailable/quota errors, malformed output, untrusted citations and stale evidence. The label says whether Gemini or a local source summary answered.

The assistant cannot import/write the admission model, choose a deadline, access the reminder vault or send messages. It stores only the current public answer in the private session. Multilingual generation follows the selected language code when enabled, but freeform topic retrieval is still English-oriented. Fourteen UI languages are draft resources; they are not evidence of qualified multilingual legal review.

Provider terms, free-service processing and regional restrictions are documented in [provider research](../research/providers-phase2.md). Live generation has not been tested. The independent PatriotAI configuration remains a university account task and has no access to private application state.

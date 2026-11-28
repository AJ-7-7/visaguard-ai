# VisaGuard AI Localization Review

Prepared November 27, 2026. This resource package adds core interface wording and notification drafts for 14 languages. It does not establish that the full application, legal explanations, assistant responses or external delivery are available in those languages.

## Current Status

Every resource is a UTF-8 JSON file under `src/visaguard/locales`. Each contains exactly 67 interface keys and six notification templates, together with its language code, English name, native name, text direction and review status.

| Code | Language | Native name | Direction | Review status |
| --- | --- | --- | --- | --- |
| en | English | English | Left to right | `source_approved` |
| ar | Arabic | العربية | Right to left | `draft` |
| es | Spanish | Español | Left to right | `draft` |
| fr | French | Français | Left to right | `draft` |
| zh | Chinese, Simplified script | 简体中文 | Left to right | `draft` |
| hi | Hindi | हिन्दी | Left to right | `draft` |
| ur | Urdu | اردو | Right to left | `draft` |
| pt | Portuguese | Português | Left to right | `draft` |
| de | German | Deutsch | Left to right | `draft` |
| ru | Russian | Русский | Left to right | `draft` |
| tr | Turkish | Türkçe | Left to right | `draft` |
| bn | Bengali | বাংলা | Left to right | `draft` |
| ja | Japanese | 日本語 | Left to right | `draft` |
| ko | Korean | 한국어 | Left to right | `draft` |

The English notification copy is the exact source supplied for this task. Its `source_approved` label means it is the designated source text; it does not imply an independent legal, accessibility or linguistic assessment. All other strings are AI-assisted drafts without independent native-speaker or qualified legal-language review. Their presence must not be described as certified, professionally verified or complete multilingual support.

Portuguese wording currently follows common Brazilian usage. Spanish is intended as broadly understandable wording without a regional designation. Chinese uses Simplified characters. Arabic uses formal written Arabic. These choices need audience review; a language code alone does not establish coverage of all regional varieties.

## Runtime Use and Fallback

Core translated interface labels may be offered with a visible disclosure that the interface is partially translated and still under review. Long explanations, legal guidance, policy citations and any untranslated content should remain in English with a clear fallback notice. Selecting a language must not imply that the assistant can answer reliably in that language.

**Non-English notification templates remain disabled for delivery until qualified review.** The runtime must use the English source notification when the requested language has draft status. A preview of draft wording, if offered for review, must be visibly labeled as a draft and must not bypass the delivery restriction. A language preference does not consent to sending private context to a translation service.

Missing or unknown locale codes, missing keys and malformed resources should fall back to the English source safely. Do not substitute a machine-generated translation at runtime. Use the localized display strings only; application decisions must use stable internal codes rather than matching translated button text.

The `country` interface key is labeled as a telephone calling code. It does not ask for nationality, residence or a legal jurisdiction. `admission_type` refers to the class of admission; it must not be relabeled as visa validity. `recorded_date` is a recorded deadline, without a claim that the application verified a government record. `bond` is a reported amount rather than an automatically determined obligation.

## Notification Template Contract

| Template | Exact replacement fields | Meaning to preserve |
| --- | --- | --- |
| `discreet` | None | Generic travel reminder; no dates, names or detailed immigration information |
| `detail` | `{days}`, `{date}` | Recorded date and remaining days; request independent verification of the official admission record |
| `urgent` | `{date}` | Recorded deadline and a prompt to review departure arrangements |
| `passed` | None | Recorded deadline passed; verify official information and obtain qualified help if needed |
| `verify` | `{code}` | Verification code, ten-minute expiry and a warning not to share it |
| `manage` | None | Use the private management code and keep it safe |

The field names, braces and counts must remain unchanged. Never translate the identifiers `days`, `date` or `code`, add a placeholder, insert a format expression, or calculate a new value in a translation. Values must come from the deterministic application logic and appropriate secure code flow. A language resource cannot change an official date, grant an extension, declare a violation or guarantee a bond refund.

Dates should be formatted unambiguously by application code, with the selected time zone applied by the date engine. The resources do not perform calendar conversion, change calendar systems or infer local date formats. Codes, email addresses, phone numbers and dates require careful direction isolation in right-to-left layouts so their displayed order remains correct.

## Review and Promotion Procedure

1. Assign a qualified reviewer fluent in the target language and familiar with the intended users. For admission, bond and deletion terminology, include an appropriate domain reviewer. Record actual names, roles, locale variant and review date only after review occurs.
2. Give reviewers the English source, UI context, screenshots and sample output for each message. Use synthetic dates and destinations. Review the full meaning, not isolated word substitutions.
3. Check that the translation preserves uncertainty and individual verification, distinguishes visa validity from authorized stay, avoids definitive legal conclusions and does not strengthen a deletion or delivery claim.
4. Review plain language, appropriate formality, cultural clarity, disability access, regional vocabulary and gendered phrasing. Rework Hindi, Urdu and Russian first-person confirmation wording if user testing identifies a clearer inclusive form.
5. Test singular and plural quantities, zero, past dates, month names and long translated values. Arabic and Russian have multiple plural forms. The current single-template format does not provide a complete pluralization system; introduce and test a supported plural-selection design before claiming polished locale-specific grammar.
6. Inspect the actual desktop and mobile UI, keyboard navigation and screen-reader output. Verify Arabic/Urdu shaping, punctuation, mixed-direction values, aligned controls and readable font fallback. The `direction` field alone is not proof of working right-to-left support.
7. Re-run key and placeholder checks, review the exact diff and confirm that notification language restrictions still apply. Test SMS encoding and segment counts where real SMS is later enabled; non-Latin text can alter message length and provider costs. No sending is required for language review.
8. Record approvals and unresolved issues in a review record. A future promotion requires an explicit reviewed-notification state supported by schema, runtime gating and tests. Do not change `draft` to `source_approved` merely to make delivery work. The current package intentionally approves only English source notifications.
9. Re-review affected locales whenever the source wording, privacy behavior, confirmation flow, dates or policies change. Keep the English fallback available until the new wording passes review.

Suggested review record fields: locale and regional variant; source version or commit; resource hash; reviewer and role; date; interface result; notification result; RTL/accessibility result; unresolved issues; approval scope. Keep that evidence separate from sensitive traveler information.

## Validation and Limits

Resource checks verify the expected 14 codes, exact key sets, nonempty strings, required metadata and identical placeholder sets. Sample formatting checks confirm that each notification accepts only its required replacement fields. These checks protect the resource contract; they do not establish translation quality, legal accuracy, full UI coverage or reliable external delivery.

No real messages were sent to evaluate these resources. No external translation service was used. Existing public-source citations and policy review status remain authoritative for educational content; translating interface labels does not refresh or legally validate that content.

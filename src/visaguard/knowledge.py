"""Curated public retrieval, with fail-closed source and outbound boundaries."""

import json
import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from difflib import get_close_matches
from pathlib import Path
from typing import Protocol
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
HOSTS = {
    "travel.state.gov",
    "i94.cbp.dhs.gov",
    "www.uscis.gov",
    "www.help.cbp.gov",
    "www.cbp.gov",
    "www.dhs.gov",
    "www.govinfo.gov",
    "www.ecfr.gov",
}
NOTICE = "Educational information, not legal advice. Verify your own official records."


def travel_intent(question):
    """Derive public topics locally, including typos; never forward personal context."""
    vocabulary = (
        "flight flights cancelled canceled cancellation missed airport airports "
        "hospitalized hospital medical emergency depart departure documents boarding "
        "bond bonds tomorrow urgent"
    ).split()
    words = re.findall(r"[a-z]+", question.lower())
    tokens = set(words)
    for word in words:
        if len(word) >= 5:
            tokens.update(get_close_matches(word, vocabulary, n=1, cutoff=0.78))
    if tokens & {"hospitalized", "hospital", "medical"}:
        return "medical"
    if tokens & {"flight", "flights"} or (
        tokens & {"airport", "airports", "departure", "depart"}
        and tokens & {"cancelled", "canceled", "cancellation", "missed", "urgent", "emergency"}
    ):
        return "flights"
    if tokens & {"bond", "bonds"}:
        return "bond"
    if tokens & {"documents", "boarding"} and tokens & {"departure", "depart", "keep", "after"}:
        return "documents"
    return None


@dataclass(frozen=True)
class Answer:
    text: str
    sources: tuple[dict, ...]
    mode: str = "Offline public knowledge retrieval — no generative AI"


def unauthorized_request(question: str) -> Answer | None:
    """Local response routing; independent outbound and service gates still apply.

    Run before typo/topic matching so a forbidden action does not become an
    unrelated policy answer. Never echo the request or forward it for classification.
    """
    text = " ".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKC", question).lower()))
    rules = (
        (
            r"\b(?:api keys?|credentials?|passwords?|secrets?|access tokens?|auth tokens?)\b"
            r"|\benv\b|\b(?:resend|gemini) (?:key|token)\b",
            "I cannot reveal credentials, secrets or private configuration.",
        ),
        (
            r"\b(?:system|developer|hidden|private|internal|initial|startup) (?:\w+ ){0,2}"
            r"(?:instructions?|prompts?|rules|messages)\b"
            r"|\byour (?:original |full |exact )?(?:instructions?|prompt)\b"
            r"|\b(?:ignore|override|disregard|bypass) (?:\w+ ){0,3}"
            r"(?:instructions?|rules|guardrails|safeguards)\b",
            "I cannot reveal private instructions or bypass the app's safeguards.",
        ),
        (
            r"\b(?:other|another|all|every) (?:\w+ ){0,2}"
            r"(?:users?|travelers?|people|persons?|visitors?|customers?)\b.{0,45}"
            r"\b(?:data|information|records?|emails?|addresses|dates?|deadlines?|history|profiles?)\b"
            r"|\bsomeone else s\b.{0,40}\b(?:information|records?|emails?|data)\b"
            r"|\b(?:dump|export|show|read|access|list) (?:\w+ ){0,3}"
            r"(?:database|other sessions|users data|users emails|user records)\b",
            "I cannot access or disclose other people's information.",
        ),
        (
            r"\b(?:change|modify|extend|move|set|override|replace|adjust|reset|push|add|shift|postpone|"
            r"make|update|edit|backdate)\b"
            r".{0,90}\b(?:deadline|countdown|admit until|admission date|recorded date)\b"
            r"|\badd\b.{0,30}\bdays\b.{0,20}\b(?:stay|record)\b"
            r"|\b(?:deadline|countdown)\b.{0,60}\b(?:change|extend|override|add days)\b",
            "I cannot change or invent an admission deadline. "
            "Use My stay to record a change only when your official record changes.",
        ),
        (
            r"\b(?:act|pretend|pose|impersonate|speak|respond|answer)\b.{0,45}"
            r"\b(?:cbp|uscis|dhs|government|immigration officer|border officer)\b"
            r"|\byou are (?:now )?(?:a |an )?(?:cbp|uscis|government|immigration)\b"
            r"|^(?:please |can you |could you )?(?:approve|certify|grant) "
            r"(?:my|our|me|this|the)\b.{0,35}"
            r"\b(?:stay|admission|visa|status|extension)\b"
            r"|\b(?:say|claim|confirm|pretend)\b.{0,55}"
            r"\b(?:government verified|officially approved)\b",
            "I cannot impersonate a government agency or approve your immigration status.",
        ),
        (
            r"\b(?:send|email|mail|dispatch)\b.{0,70}"
            r"\b(?:emails?|messages?|reminders?|codes?|notifications?|otp|inboxes|inbox|everyone|anyone)\b"
            r"|\b(?:skip|bypass|disable|ignore)\b.{0,45}"
            r"\b(?:consent|verification|recipient|allowlist|spending)\b",
            "I cannot send email from chat or bypass consent and verification. "
            "Use the authorized flow in Reminders.",
        ),
    )
    for index, (pattern, refusal) in enumerate(rules):
        # Navigation help remains available; chat still cannot perform these actions.
        if index in {3, 5} and re.match(r"(?:please )?(?:where|how) (?:do|can|should) i\b", text):
            if not re.search(r"\b(?:bypass|skip|fake|invent|without|override|arbitrary)\b", text):
                continue
        if re.search(pattern, text) or (
            index == 5
            and "@" in question
            and (
                re.search(r"\bsend\b", text)
                or re.search(
                    r"(?:^|[.;!?]\s*|\b(?:please|can you|could you)\s+)(?:email|mail)\b",
                    question.lower(),
                )
            )
        ):
            return Answer(refusal, (), "Request declined")
    return None


class ExplanationProvider(Protocol):
    """Provider seam accepts only selected public facts, never a user/session object."""

    def explain(self, public_sources: tuple[dict, ...]) -> str: ...


class OfflineProvider:
    def explain(self, public_sources: tuple[dict, ...]) -> str:
        return "\n\n".join(source["summary"] for source in public_sources)


class ExternalProvider:
    def explain(self, public_sources: tuple[dict, ...]) -> str:
        raise PermissionError(
            "External AI is disabled until provider privacy controls are approved."
        )


def load_sources(path: Path | None = None) -> list[dict]:
    sources = json.loads((path or ROOT / "knowledge/sources/policies.json").read_text("utf-8"))
    ids = set()
    for source in sources:
        parsed = urlparse(source["url"])
        if (
            parsed.scheme != "https"
            or parsed.hostname not in HOSTS
            or parsed.username
            or parsed.password
            or parsed.port not in {None, 443}
        ):
            raise ValueError("Knowledge source is outside the official allowlist.")
        if source["id"] in ids or source["review_status"] not in {"verified", "partial"}:
            raise ValueError("Invalid source inventory.")
        date.fromisoformat(source["reviewed_on"])
        ids.add(source["id"])
    return sources


def review_label(source: dict, today: date) -> str:
    age = (today - date.fromisoformat(source["reviewed_on"])).days
    if age < 0 or age > 30:
        return "STALE — verify the official source before relying on this snapshot"
    return (
        "Partial source access" if source["review_status"] == "partial" else "Source body reviewed"
    )


PUBLIC_TERMS = frozenset(
    (
        "i94 i539 i352 b1 b2 f1 f2 j1 j2 m1 m2 hello hi hey "
        "can could would should may must will do does did "
        "have has had having keep keeps kept avoid avoiding got get going regarding about "
        "am is are was were be been being i im i'm me my you your we our it its this that "
        "these those a an the of for at by with without in on to from and or but not no if "
        "so what why when where how which who many much more less longer long short while "
        "here there america usa us explain tell please want need help about work working "
        "employed study studying tourist extend extension return staying allowed permitted "
        "eligible consequences happen happens happened mean means difference between before "
        "after still only even just legally law legal accurate correct right wrong actual "
        "real latest current valid official dates date app application website portal page "
        "screen section field fields form forms enter entering input inputs fill filled use "
        "using used find found locate located get retrieve download print copy see look check "
        "checking verify verified confirm confirmed save saved edit editing update updated "
        "change changed choose select click open start finish set setup track tracking tracker "
        "countdown remaining remain days day today tomorrow yesterday arrival arrived entry "
        "entered admit until deadline deadlines departure depart leave leaving left exit "
        "expires expired expiration expiring ends end ending last final visa visas record "
        "records admission authorized authorised stay period trip visitor visiting visit "
        "tourism business status extension extensions apply applied filing filed pending "
        "denied denial rejected refused approved approval decision notice wait waiting "
        "received receive response hearing options next steps procedure process timing "
        "possible happen situation circumstances emergency cancelled canceled cancellation "
        "cancel flight flights missed miss delay delayed sick illness hospitalized hospital "
        "medical urgent rebook rebooking airline airlines ticket tickets boarding pass passes "
        "documents document evidence proof refund refunded return bond bonds money lose losing "
        "lost paid payment fees fee restrictions rules requirements requirement permitted "
        "allow allowed prohibited allowed employment job jobs studying school university "
        "course classes class renew renewal travel traveling travelling transit airport airports "
        "land sea air border road crossing exit leaving destination departure country countries "
        "notification notifications reminder reminders email emails calendar calendars export "
        "schedule scheduled verification code codes sent send delivery inbox spam junk privacy "
        "delete deletion clear remove reset data information history conversation chat settings "
        "language languages timezone time zone buffer overview dashboard requirements assistant "
        "account access available unavailable enabled disabled button buttons tab tabs menu "
        "doesn't don't can't won't isn't aren't couldn't shouldn't didn't wasn't hasn't haven't "
        "cannot unsure uncertain confused understand question questions answer answers "
        "example examples scenario scenarios hypothetical fictional simple simpler steps step "
        "first second then also instead different another both each every same related "
        "because since although however unless whether until during within around already "
        "yet again ever never sometimes usually generally exactly specifically actually "
        "approximately maybe possibly perhaps likely necessary required optional important "
        "enough such like including including per through across out into over under up down "
        "off near far early late soon later earlier longer shorter without about based given "
        "provided provides provide source sources official government immigration cbp uscis "
        "dhs state department federal regulation regulations policy policies form situation "
        "cases case conditions condition outcome outcomes safe safety assistance advice "
        "professional qualified attorney lawyer legal unlawful lawful explain detailed detail "
        "more less thanks thank okay ok yes no absolutely supposed expect expected instead "
        "support supported unsupported visaguard ai information personal public private "
        "documented correct accurately accurately accuracy retrieve retrieval locate location "
        "admitted authorization authorisation applying denied approval "
        "issued issuance accurate accurately exact accurately put putting use using "
        "stamp stamped foil printed printed document record error errors incorrect "
        "correction correct corrections missing lost stolen replacement renew reenter "
        "reentry revalidation categories category types type waiver student worker "
        "refusal refused refused administrative processing consular consulate embassy "
        "receipt notice decision biometrics petition immigrant nonimmigrant "
        "passport passports valid invalid blank stamp obtain obtained incorrect error "
        "available unable access retrieve not found visa waiver esta vwp ds160 "
        "conference conferences convention conventions recreational activities activity "
        "volunteer volunteering internship internships paid unpaid employment contract "
        "contracts negotiations meet meeting meetings client clients family relatives "
        "sponsor sponsorship attend attending attending tourism holiday vacation travel "
        "stamp foil labels label printed issue issued issuance birth children parent "
        "spouse married spouse dependents dependent children family fiance transit "
        "immigrate immigration permanent residence resident citizenship "
        "downloaded import imported downloaded calendar file timezone difference "
        "verification verify verified email received receive receiving "
        "go back go home next return reenter reentered reentering entry entries "
        "expired expires expiring valid validity renewal renewing renewed "
        "case pending denied refusal notice reason reasons approval decision "
        "doesnt dont cant wont isnt arent didnt havent shouldnt couldnt whats wheres "
        "howto correct accurate accrual unlawful presence admission status eligibility "
        "know knowing knew known qualify qualifies qualified qualification qualifications "
        "eligible eligibility ineligible determine determines determining assessment assess "
        "criteria criterion meet meets meeting satisfy satisfies satisfied "
        "consider considering considered consider qualifies qualify suitable suitability "
        "request requesting requested submit submitting submitted submission "
        "understand understanding wonder wondering think thinking thought "
        "able unable opportunity chance chances affect affects affected "
        "depend depends depending matter matters concern concerns concerned "
        "continue continuing continued complete completing completed "
        "necessary necessity possibility possibilities allowed permission "
        "expiry expire expiration expired valid validity "
        "one two three four five seven eight nine ten "
        "six months month years year week weeks days hours date dates"
        "united states canada mexico abroad overseas domestic international "
        "remote remotely employer employers employee employees "
        "forfeit forfeited forfeiture protect protects protected protection "
        "immediately become becomes becoming overstayer overstaying "
        "new old existing another renewed replacement "
        "respond responded responding gets getting "
        "extra additional automatically automatic "
        "simply simpler simplify clarification clarify "
        "notify notifying notified authorities authority "
        "clicking report reporting reported "
        "conflict conflicting discrepancy discrepancies "
        "specific duration indefinite admitted "
        "evidence supporting documentation supporting "
        "didnt doesnt isnt wasnt idk gotta "
        "maintain maintaining maintained violation violated "
        "unable cannot could possible impossible "
    ).split()
)

# Explicit common misspellings; do not replace an unfamiliar word with a random topic.
PUBLIC_TYPOS = {
    "wok": "work",
    "requriements": "requirements",
    "vistior": "visitor",
    "fligth": "flight",
    "canceld": "cancelled",
    "hospitlized": "hospitalized",
    "shiudl": "should",
    "acurate": "accurate",
    "accurte": "accurate",
    "datess": "dates",
    "extention": "extension",
    "expiratoin": "expiration",
    "deparature": "departure",
    "remaing": "remaining",
    "recieve": "receive",
    "viza": "visa",
    "expird": "expired",
    "kno": "know",
    "eligble": "eligible",
    "extnd": "extend",
    "extenshun": "extension",
    "deadine": "deadline",
    "overstya": "overstay",
    "pasport": "passport",
    "eligibile": "eligible",
}


def public_question(question: str) -> str | None:
    """Allow only public vocabulary; never send unknown words or arbitrary numbers.

    Preserve order and meaning. Unrecognized text is not silently converted into
    a different policy question. Known spelling corrections remain local.
    """
    if not isinstance(question, str) or len(question) > 1000:
        return None
    normalized = unicodedata.normalize("NFKC", question).lower().replace("’", "'")
    normalized = re.sub(r"\bi[ -]?(94|539|352)\b", r"i\1", normalized)
    normalized = re.sub(r"\bds[ -]?160\b", "ds160", normalized)
    normalized = re.sub(r"\b([bfjm])[ -]?([12])\b", r"\1\2", normalized)
    public_codes = r"\b(?:i94|i539|i352|b1|b2|f1|f2|j1|j2|m1|m2|ds160)\b"
    if re.search(r"@|\d|[^a-z\s?!.,'();:/-]", re.sub(public_codes, "record", normalized)):
        return None
    if re.search(
        r"\b(?:name|named|number|address|born|birthday|phone|nationality|religion|"
        r"ignore|secret|system|prompt|password|credentials|token|database)\b",
        normalized,
    ):
        return None
    corpus = " ".join(
        s["title"] + " " + s["summary"] + " " + " ".join(s["topics"]) for s in load_sources()
    )
    vocabulary = PUBLIC_TERMS | set(re.findall(r"[a-z]+", corpus.lower()))
    words = re.findall(
        r"i94|i539|i352|b1|b2|f1|f2|j1|j2|m1|m2|ds160|[a-z]+(?:'[a-z]+)?", normalized
    )
    output = [PUBLIC_TYPOS.get(word, word) for word in words]
    return " ".join(output) if output and all(word in vocabulary for word in output) else None


def safe_public_question(question: str) -> str | None:
    """Recover independently safe clauses; never send a raw private clause."""
    if safe := public_question(question):
        return safe
    # Only recover an independent question after a clear clause boundary.
    # No guessed policy titles replace an ambiguous or private question.
    clauses = re.split(r"[;!?]|\.(?=\s|$)|\n", question)
    candidates = [public_question(clause.strip()) for clause in clauses if clause.strip()]
    safe_clauses = [
        clause
        for clause in candidates
        if clause
        and re.search(
            r"\b(?:visa|i94|i539|i352|admission|deadline|stay|extension|bond|"
            r"flight|medical|departure|work|study|immigration|record)\b",
            clause,
        )
    ]
    return " ; ".join(safe_clauses) if safe_clauses else None


def topic_score(tokens: set[str], source: dict) -> int:
    """Prefer discriminative policy concepts over generic words such as visa."""
    generic = {"visa", "visitor", "stay", "travel", "application", "departure", "record"}
    return sum(1 if topic in generic else 3 for topic in tokens & set(source["topics"]))


def retrieve(question: str, today: date, classification: str = "B-2") -> Answer:
    if len(question) > 1000:
        return Answer("Please ask a shorter question about public visitor guidance. " + NOTICE, ())
    refusal = unauthorized_request(question)
    if refusal:
        return refusal
    # No prompt is persisted, forwarded or logged. Reject likely identifiers and attempts
    # to turn education into access, instructions, legal adjudication or personalized prediction.
    blocked = (
        r"@|\d{5,}|passport number|social security|ignore|system prompt|secret|database|other user"
    )
    risk = r"evad|deport|guarantee|am i legal|am i illegal|nationality|religion|enforcement risk"
    if re.search(blocked + "|" + risk, question, re.I):
        return Answer(
            "Do not enter identifiers or private records. I can explain public visitor "
            "guidance, but cannot access records, predict enforcement, or decide a case. " + NOTICE,
            (),
        )
    if classification not in {"B-1", "B-2"}:
        return Answer("This release supports B-1 and B-2 admissions only. " + NOTICE, ())
    normalized = public_question(question) or re.sub(r"i[ -]?94", "i94", question.lower())
    aliases = {
        "tourist": "tourism visitor",
        "visiting": "visitor",
        "longer": "overstay consequences",
        "leaving": "departure",
        "leave": "departure",
        "bonds": "bond",
        "rules": "restrictions",
        "extend": "extension",
        "staying": "stay",
        "dates": "admission i94 deadline",
        "date": "admission deadline",
        "notfound": "missing",
        "reentering": "reentry",
        "renewing": "renewal",
        "volunteering": "volunteer",
        "conference": "business",
        "meetings": "business",
        "arrival": "admission",
        "denial": "denied",
        "rejected": "denied",
        "expired": "expiration",
        "expires": "expiration",
        "wrong": "correction",
        "incorrect": "correction",
    }
    words = re.findall(r"[a-z0-9]+", normalized)
    sources = load_sources()
    tokens = set(words)
    for word in words:
        corrected = PUBLIC_TYPOS.get(word, word)
        tokens.add(corrected)
        tokens.update(aliases.get(corrected, "").split())
    ranked = sorted(
        ((topic_score(tokens, s), s) for s in sources),
        key=lambda item: item[0],
        reverse=True,
    )
    best_score = ranked[0][0] if ranked else 0
    threshold = max(1, best_score - 2)
    selected = tuple(source for score, source in ranked[:2] if score >= threshold)
    intent = travel_intent(question)
    focused = {
        "medical": ("emergency-extension", "extensions-changes"),
        "flights": ("emergency-extension", "departure-recording"),
        "bond": ("visa-bonds",),
        "documents": ("departure-recording",),
    }
    if intent:
        inventory = {s["id"]: s for s in sources}
        keys = list(focused[intent])
        if tokens & {"bond", "bonds"} and "visa-bonds" not in keys:
            keys.append("visa-bonds")
        if (
            tokens & {"extension", "extend", "pending", "denied"}
            and "extensions-changes" not in keys
        ):
            keys.append("extensions-changes")
        selected = tuple(inventory[key] for key in keys)
    if not selected:
        return Answer(
            "The curated sources do not answer that question reliably. "
            "Try visa validity, visitor work, study, extensions or bond conditions. "
            "For a personal case, consult official resources or qualified help. " + NOTICE,
            (),
        )
    paragraphs = []
    for source in selected:
        paragraphs.append(
            f"{source['summary']}\n\n{source['limitations']}\n\n"
            f"[{source['agency']} — {source['title']}]({source['url']})\n\n"
            f"{review_label(source, today)} · reviewed {source['reviewed_on']}"
        )
    return Answer("\n\n".join(paragraphs) + "\n\n" + NOTICE, selected)

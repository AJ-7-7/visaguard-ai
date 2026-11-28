"""Global numbering metadata is validation, never a promise of SMS delivery."""

import re
import unicodedata
from dataclasses import dataclass

import phonenumbers as pn
import pycountry
from email_validator import EmailNotValidError, validate_email


@dataclass(frozen=True)
class CallingRegion:
    iso: str
    name: str
    dial: int

    @property
    def label(self):
        return f"{self.name} (+{self.dial}) · {self.iso}"


def calling_regions() -> list[CallingRegion]:
    result = []
    for iso in pn.SUPPORTED_REGIONS:
        country = pycountry.countries.get(alpha_2=iso)
        name = (
            country.name
            if country
            else {"AC": "Ascension Island", "TA": "Tristan da Cunha", "XK": "Kosovo"}.get(iso, iso)
        )
        result.append(CallingRegion(iso, name, pn.country_code_for_region(iso)))
    return sorted(result, key=lambda region: region.name.casefold())


@dataclass(frozen=True, repr=False)
class Phone:
    e164: str
    international: str
    national: str
    region: str | None
    region_changed: bool
    sms_candidate: bool


def parse_phone(value: str, region: str | None = None, *, sms=False) -> Phone:
    """Strict syntax before metadata parsing; no vanity conversion or digit stripping.

    Region is a dialing context, not nationality. Explicit +/local IDD overrides it
    only when the destination region can be resolved. SMS type is a conservative
    eligibility filter, not proof of ownership or carrier delivery capability.
    """
    if not value or not value.strip():
        raise ValueError("Enter a phone number.")
    if len(value) > 80:
        raise ValueError("Enter a valid number for the selected country.")
    if re.search(r"ext|[xX#;]", value, re.I):
        raise ValueError("SMS destinations cannot contain extensions.")
    clean = ""
    for char in value:
        if char.isdecimal():
            clean += str(unicodedata.decimal(char))
        elif unicodedata.category(char) == "Zs":
            clean += " "
        elif char in "+().-":
            clean += char
        else:
            raise ValueError("Use digits, spaces, dashes, parentheses or periods only.")
    clean = clean.strip()
    if clean.count("+") > 1 or ("+" in clean and not clean.startswith("+")):
        raise ValueError("Place one + before the international calling code.")
    depth = 0
    for char in clean:
        depth += (char == "(") - (char == ")")
        if depth not in {0, 1}:
            raise ValueError("Check the parentheses in this phone number.")
    if depth:
        raise ValueError("Check the parentheses in this phone number.")
    if region is not None and region not in pn.SUPPORTED_REGIONS:
        raise ValueError("Choose a supported calling country.")
    if not region and not clean.startswith("+"):
        raise ValueError("Choose a country or include the international + calling code.")
    try:
        number = pn.parse(clean, region, keep_raw_input=True)
    except pn.NumberParseException as exc:
        if exc.error_type in {
            pn.NumberParseException.TOO_SHORT_AFTER_IDD,
            pn.NumberParseException.TOO_SHORT_NSN,
        }:
            raise ValueError("This phone number is incomplete.") from None
        raise ValueError("Enter a valid number for the selected country.") from None
    if number.extension:
        raise ValueError("SMS destinations cannot contain extensions.")
    possible = pn.is_possible_number_with_reason(number)
    if possible in {pn.ValidationResult.TOO_SHORT, pn.ValidationResult.IS_POSSIBLE_LOCAL_ONLY}:
        raise ValueError("This phone number is incomplete.")
    if possible != pn.ValidationResult.IS_POSSIBLE or not pn.is_valid_number(number):
        raise ValueError("Enter a valid number for the selected country.")
    explicit = number.country_code_source in {
        pn.CountryCodeSource.FROM_NUMBER_WITH_PLUS_SIGN,
        pn.CountryCodeSource.FROM_NUMBER_WITH_IDD,
    }
    detected = pn.region_code_for_number(number)
    if not explicit and region and not pn.is_valid_number_for_region(number, region):
        raise ValueError("This number belongs to another country. Include its + calling code.")
    if detected is None:
        if region and pn.is_valid_number_for_region(number, region):
            detected = region
        else:
            raise ValueError("Choose the country for this shared calling code.")
    candidate = pn.number_type(number) in {
        pn.PhoneNumberType.MOBILE,
        pn.PhoneNumberType.FIXED_LINE_OR_MOBILE,
    }
    if sms and not candidate:
        raise ValueError("This number type is not supported for SMS. Try email instead.")
    return Phone(
        pn.format_number(number, pn.PhoneNumberFormat.E164),
        pn.format_number(number, pn.PhoneNumberFormat.INTERNATIONAL),
        pn.format_number(number, pn.PhoneNumberFormat.NATIONAL),
        detected if detected in pn.SUPPORTED_REGIONS else None,
        bool(region and detected != region),
        candidate,
    )


def normalize_phone(value: str, region: str | None = None, *, sms=False) -> str:
    return parse_phone(value, region, sms=sms).e164


def normalize_email(value: str) -> str:
    try:
        # No DNS request and no address leakage during validation.
        result = validate_email(value.strip(), check_deliverability=False, allow_smtputf8=False)
        return result.ascii_email
    except EmailNotValidError:
        raise ValueError("Enter a valid email address.") from None

import phonenumbers as pn
import pytest

from visaguard.phone import calling_regions, normalize_phone, parse_phone


@pytest.mark.parametrize(
    "value",
    [
        "202-555-0123",
        "202 555 0123",
        "(202) 555.0123",
        " +1 (202) 555-0123 ",
        "２０２ ５５５ ０１２３",
        "٢٠٢ ٥٥٥ ٠١٢٣",
        "202\u00a0555\u202f0123",
    ],
)
def test_legitimate_variations(value):
    phone = parse_phone(value, "US", sms=True)
    assert phone.e164 == "+12025550123"
    assert phone.international == "+1 202-555-0123"
    assert phone.national == "(202) 555-0123"
    assert phone.region == "US" and not phone.region_changed


@pytest.mark.parametrize(
    "value,region,expected",
    [
        ("07700 900123", "GB", "+447700900123"),
        ("011 44 7400 123456", "US", "+447400123456"),
        ("00 1 202 555 0123", "GB", "+12025550123"),
        ("+1 416 555 0123", "US", "+14165550123"),
        ("+44 (0) 7400 123456", "US", "+447400123456"),
    ],
)
def test_prefixes_trunks_and_shared_codes(value, region, expected):
    # UK drama-only mobile ranges are deliberately not libphonenumber-valid.
    if "7700" in value:
        with pytest.raises(ValueError):
            parse_phone(value, region)
        return
    phone = parse_phone(value, region)
    assert phone.e164 == expected
    assert phone.region_changed


def test_all_regions_have_metadata_round_trip():
    assert len(calling_regions()) == 245
    for region in calling_regions():
        number = pn.example_number_for_type(
            region.iso, pn.PhoneNumberType.MOBILE
        ) or pn.example_number(region.iso)
        if number is None:
            continue
        expected = pn.format_number(number, pn.PhoneNumberFormat.E164)
        national = pn.format_number(number, pn.PhoneNumberFormat.NATIONAL)
        assert normalize_phone(national, region.iso) == expected, region.iso
        assert normalize_phone(expected) == expected, region.iso


@pytest.mark.parametrize(
    "value",
    [
        "1-800-FLOWERS",
        "202a5550123",
        "202/555/0123",
        "+1+2025550123",
        "2025550123!",
        "(202 5550123",
        "202)5550123(",
        "2025550123\n",
        "202\t5550123",
        "202\u200b5550123",
        "+12025550123 x42",
        "+12025550123;ext=42",
        "+12025550123#42",
        "+999123456789",
        "²025550123",
        "2025550123000000000000",
    ],
)
def test_strict_syntax_and_impossible_numbers(value):
    with pytest.raises(ValueError):
        parse_phone(value, "US", sms=True)


def test_incomplete_local_ambiguity_and_sms_eligibility():
    with pytest.raises(ValueError, match="incomplete"):
        parse_phone("202555", "US")
    with pytest.raises(ValueError, match="incomplete"):
        parse_phone("5550123", "US")
    with pytest.raises(ValueError, match="Choose a country"):
        parse_phone("2025550123")
    with pytest.raises(ValueError, match="another country"):
        parse_phone("4165550123", "US")
    assert parse_phone("+1 416 555 0123", "US").region == "CA"
    fixed = pn.example_number_for_type("GB", pn.PhoneNumberType.FIXED_LINE)
    value = pn.format_number(fixed, pn.PhoneNumberFormat.E164)
    assert not parse_phone(value).sms_candidate
    with pytest.raises(ValueError, match="not supported for SMS"):
        parse_phone(value, sms=True)

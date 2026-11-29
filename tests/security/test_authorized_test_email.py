"""Private recipient configuration reuses the existing bounded presentation gate."""

import json
from dataclasses import asdict
from datetime import UTC, datetime, timedelta

import pytest

from visaguard.config import settings
from visaguard.demo_email import DemoEmailManager
from visaguard.diagnostics import inspect_config
from visaguard.providers import destination_hash

ADDRESS = "Visitor+test@example.com"


@pytest.mark.parametrize("source", ["secrets", "environment"])
def test_authorized_email_is_normalized_and_only_its_hash_is_retained(source):
    recipient = {"AUTHORIZED_TEST_EMAIL": " Visitor+test@EXAMPLE.COM "}
    config = settings(
        environ={"VISAGUARD_PUBLIC_MODE": "true", **(recipient if source == "environment" else {})},
        secrets=recipient if source == "secrets" else {},
    )
    assert config.demo_destination_hash == destination_hash("email", ADDRESS)
    assert ADDRESS not in repr(asdict(config)) + json.dumps(inspect_config(config))
    assert not DemoEmailManager(config).ready()  # An inbox alone grants no sending authority.


@pytest.mark.parametrize(
    "value",
    [
        "",
        " ",
        "bad @example.com",
        "one@example.com,two@example.com",
        "Name <visitor@example.com>",
        None,
    ],
)
def test_invalid_or_empty_new_setting_never_falls_back_to_legacy_recipient(value):
    config = settings(
        environ={"VISAGUARD_PUBLIC_MODE": "true"},
        secrets={
            "AUTHORIZED_TEST_EMAIL": value,
            "DEMO_EMAIL_DESTINATION_SHA256": destination_hash("email", ADDRESS),
        },
    )
    assert not config.demo_destination_hash


def test_legacy_recipient_requires_absent_or_matching_new_setting():
    legacy = {"DEMO_EMAIL_DESTINATION_SHA256": destination_hash("email", ADDRESS)}
    for recipient in ({}, {"AUTHORIZED_TEST_EMAIL": ADDRESS}):
        config = settings(environ={"VISAGUARD_PUBLIC_MODE": "true"}, secrets=legacy | recipient)
        assert config.demo_destination_hash == legacy["DEMO_EMAIL_DESTINATION_SHA256"]
    config = settings(
        environ={"VISAGUARD_PUBLIC_MODE": "true"},
        secrets=legacy
        | {
            "AUTHORIZED_TEST_EMAIL": "another@example.com",
        },
    )
    assert not config.demo_destination_hash


def test_server_environment_recipient_is_effective_and_dotenv_cannot_enable_public_delivery(
    tmp_path,
):
    path = tmp_path / "private.env"
    path.write_text("AUTHORIZED_TEST_EMAIL=ignored@example.com\n")
    config = settings(path, environ={"VISAGUARD_PUBLIC_MODE": "true"}, secrets={})
    assert not config.demo_destination_hash
    config = settings(
        path,
        environ={
            "VISAGUARD_PUBLIC_MODE": "true",
            "AUTHORIZED_TEST_EMAIL": ADDRESS,
        },
        secrets={"AUTHORIZED_TEST_EMAIL": "another@example.com"},
    )
    assert config.demo_destination_hash == destination_hash("email", ADDRESS)


def test_new_recipient_still_requires_every_existing_grant_gate():
    now = datetime.now(UTC)
    complete = {
        "AUTHORIZED_TEST_EMAIL": ADDRESS,
        "DEMO_EMAIL_ENABLED": True,
        "DEMO_EMAIL_SPENDING_AUTHORIZED": True,
        "DEMO_OPERATOR_TOKEN_SHA256": "a" * 64,
        "DEMO_EMAIL_GRANT_ID": "b" * 32,
        "DEMO_EMAIL_STARTS_AT": now.isoformat(),
        "DEMO_EMAIL_EXPIRES_AT": (now + timedelta(minutes=15)).isoformat(),
        "RESEND_API_KEY": "offline-example",  # pragma: allowlist secret
        "RESEND_FROM": "sender@example.com",
    }

    def manager(values):
        return DemoEmailManager(
            settings(environ={"VISAGUARD_PUBLIC_MODE": "true"}, secrets=values), clock=lambda: now
        )

    assert manager(complete).ready()
    for key in complete:
        incomplete = complete.copy()
        incomplete.pop(key)
        assert not manager(incomplete).ready(), key

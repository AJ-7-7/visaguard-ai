"""The private grant helper accepts a server recipient without printing it."""

import hashlib
import importlib.util
import sys
import tomllib
from pathlib import Path

import pytest

from visaguard.providers import destination_hash


@pytest.mark.parametrize("use_environment", [True, False])
def test_grant_helper_uses_private_recipient_and_retains_only_hash(
    monkeypatch, tmp_path, capsys, use_environment
):
    spec = importlib.util.spec_from_file_location(
        "prepare_demo_access",
        Path(__file__).resolve().parents[2] / "scripts/prepare_demo_access.py",
    )
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    monkeypatch.setattr(helper, "ROOT", tmp_path)
    monkeypatch.setattr(
        sys, "argv", ["prepare_demo_access", "--authorize-send", "--authorize-cost"]
    )
    if use_environment:
        monkeypatch.setenv("AUTHORIZED_TEST_EMAIL", " User+tag@EXAMPLE.COM ")
        monkeypatch.setattr(helper.getpass, "getpass", lambda *a: pytest.fail("No prompt needed"))
    else:
        monkeypatch.delenv("AUTHORIZED_TEST_EMAIL", raising=False)
        monkeypatch.setattr(helper.getpass, "getpass", lambda *a: " User+tag@EXAMPLE.COM ")
    helper.main()
    generated = (tmp_path / ".runtime/cloud-demo-settings.toml").read_text()
    values = tomllib.loads(generated)
    token = (tmp_path / ".runtime/presentation-access.txt").read_text().strip()
    assert values["DEMO_EMAIL_DESTINATION_SHA256"] == destination_hash(
        "email", "User+tag@example.com"
    )
    assert values["DEMO_OPERATOR_TOKEN_SHA256"] == hashlib.sha256(token.encode()).hexdigest()
    output = capsys.readouterr().out
    assert "User+tag" not in generated + output and token not in output
    assert values["DEMO_EMAIL_DESTINATION_SHA256"] not in output


def test_invalid_environment_recipient_does_not_fall_back_to_prompt(monkeypatch, tmp_path, capsys):
    spec = importlib.util.spec_from_file_location(
        "prepare_demo_access",
        Path(__file__).resolve().parents[2] / "scripts/prepare_demo_access.py",
    )
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    monkeypatch.setattr(helper, "ROOT", tmp_path)
    monkeypatch.setattr(
        sys, "argv", ["prepare_demo_access", "--authorize-send", "--authorize-cost"]
    )
    monkeypatch.setenv("AUTHORIZED_TEST_EMAIL", "bad @example.com")
    monkeypatch.setattr(helper.getpass, "getpass", lambda *a: pytest.fail("Must fail closed"))
    with pytest.raises(SystemExit) as error:
        helper.main()
    assert error.value.code == 2 and not (tmp_path / ".runtime").exists()
    assert "bad @example.com" not in capsys.readouterr().err

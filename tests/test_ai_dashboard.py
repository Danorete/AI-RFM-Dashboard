from pathlib import Path

import anthropic
import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "ai_dashboard.py")


def run_app(monkeypatch, api_key):
    # An empty value also stops a local .env file from supplying a real key
    monkeypatch.setenv("ANTHROPIC_API_KEY", api_key)
    return AppTest.from_file(APP, default_timeout=30).run()


def test_without_an_api_key_the_dashboard_explains_instead_of_failing(monkeypatch):
    app = run_app(monkeypatch, "")
    assert not app.exception and not app.button
    assert "no Anthropic API key" in app.info[0].value
    assert [m.value for m in app.metric] == ["5837", "10", "£2,806.69"]


def test_an_api_failure_shows_a_plain_message(monkeypatch):
    class FailingClient:
        def __init__(self, **_):
            self.messages = self

        def create(self, **_):
            raise anthropic.AnthropicError("secret detail")

    monkeypatch.setattr(anthropic, "Anthropic", FailingClient)
    app = run_app(monkeypatch, "not-a-real-key")
    app.button[0].click().run()
    assert not app.exception
    assert "try again later" in app.error[0].value and "secret" not in app.error[0].value


def test_the_dashboard_does_not_show_customer_rows(monkeypatch):
    assert not run_app(monkeypatch, "").dataframe

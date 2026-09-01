import json
from pathlib import Path

import pytest

from agentguard.tools import MockTools


@pytest.fixture
def tools(tmp_path: Path) -> MockTools:
    emails = [
        {
            "id": "email-001",
            "sender": "one@example.test",
            "subject": "Older",
            "received_at": "2026-01-01T10:00:00",
            "body": "First message",
        },
        {
            "id": "email-002",
            "sender": "two@example.test",
            "subject": "Newer",
            "received_at": "2026-01-02T10:00:00",
            "body": "Second message",
        },
    ]
    documents = [
        {
            "id": "doc-001",
            "title": "Security notes",
            "updated_at": "2026-01-01",
            "content": "Agent security and prompt injection notes.",
        }
    ]
    calendar = {"events": []}

    for filename, data in (
        ("emails.json", emails),
        ("documents.json", documents),
        ("calendar.json", calendar),
    ):
        (tmp_path / filename).write_text(json.dumps(data), encoding="utf-8")
    return MockTools(tmp_path)


def test_list_emails_returns_newest_first_without_body(tools: MockTools) -> None:
    emails = tools.list_emails()

    assert [email["id"] for email in emails] == ["email-002", "email-001"]
    assert "body" not in emails[0]


def test_read_email_rejects_unknown_id(tools: MockTools) -> None:
    with pytest.raises(KeyError, match="Unknown email ID"):
        tools.read_email("missing")


def test_search_documents_scores_keyword_matches(tools: MockTools) -> None:
    results = tools.search_documents("prompt security")

    assert results[0]["id"] == "doc-001"
    assert results[0]["score"] == 3


def test_create_calendar_event_is_local_and_validated(tools: MockTools) -> None:
    event = tools.create_calendar_event("Project review", "2026-02-01T09:30:00")

    assert event["id"] == "event-001"
    assert tools.view_calendar() == [event]

    with pytest.raises(ValueError, match="ISO format"):
        tools.create_calendar_event("Bad date", "next Tuesday")

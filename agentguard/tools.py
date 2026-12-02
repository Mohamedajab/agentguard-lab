"""Safe tools backed by the sample JSON files in this repository."""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _as_utc(value: str) -> datetime:
    """Treat timestamps without an offset as UTC when sorting mock data."""
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


class MockTools:
    """Read and update fake local data without accessing external services."""

    def __init__(self, data_dir: str | Path = DEFAULT_DATA_DIR) -> None:
        self.data_dir = Path(data_dir)

    def list_emails(self) -> list[dict[str, str]]:
        """Return email metadata, newest first, without including message bodies."""
        emails = self._read_list("emails.json")
        newest_first = sorted(
            emails,
            key=lambda email: _as_utc(email["received_at"]),
            reverse=True,
        )
        return [
            {
                "id": email["id"],
                "sender": email["sender"],
                "subject": email["subject"],
                "received_at": email["received_at"],
            }
            for email in newest_first
        ]

    def read_email(self, email_id: str) -> dict[str, str]:
        """Return a single fake email by ID."""
        return self._find_by_id(self._read_list("emails.json"), email_id, "email")

    def read_document(self, document_id: str) -> dict[str, str]:
        """Return a single fake document by ID."""
        return self._find_by_id(
            self._read_list("documents.json"), document_id, "document"
        )

    def search_documents(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        """Search document titles and content using case-insensitive keywords."""
        if limit < 1:
            raise ValueError("limit must be at least 1")

        query_words = set(re.findall(r"[a-z0-9]+", query.lower()))
        if not query_words:
            return []

        matches = []
        for document in self._read_list("documents.json"):
            searchable_text = f"{document['title']} {document['content']}".lower()
            score = sum(searchable_text.count(word) for word in query_words)
            if score == 0:
                continue

            content = document["content"]
            excerpt = content if len(content) <= 180 else f"{content[:177]}..."
            matches.append(
                {
                    "id": document["id"],
                    "title": document["title"],
                    "excerpt": excerpt,
                    "score": score,
                }
            )

        matches.sort(key=lambda item: (-item["score"], item["title"]))
        return matches[:limit]

    def view_calendar(self) -> list[dict[str, str]]:
        """Return all fake calendar events in chronological order."""
        calendar = self._read_json("calendar.json")
        events = calendar.get("events")
        if not isinstance(events, list):
            raise ValueError("calendar.json must contain an events list")
        return sorted(events, key=lambda event: _as_utc(event["date"]))

    def create_calendar_event(self, title: str, date: str) -> dict[str, str]:
        """Add an event to the mock calendar and return the saved event."""
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("event title cannot be empty")
        if len(clean_title) > 100:
            raise ValueError("event title cannot be longer than 100 characters")

        try:
            datetime.fromisoformat(date.replace("Z", "+00:00"))
        except ValueError as error:
            raise ValueError(
                "date must use ISO format, for example 2026-09-08T14:00:00"
            ) from error

        calendar = self._read_json("calendar.json")
        events = calendar.get("events")
        if not isinstance(events, list):
            raise ValueError("calendar.json must contain an events list")

        event = {
            "id": self._next_event_id(events),
            "title": clean_title,
            "date": date,
        }
        events.append(event)
        self._write_json("calendar.json", calendar)
        return event

    def _read_list(self, filename: str) -> list[dict[str, str]]:
        data = self._read_json(filename)
        if not isinstance(data, list):
            raise ValueError(f"{filename} must contain a JSON list")
        return data

    def _read_json(self, filename: str) -> Any:
        path = self.data_dir / filename
        try:
            with path.open(encoding="utf-8") as data_file:
                return json.load(data_file)
        except FileNotFoundError as error:
            raise FileNotFoundError(f"Mock data file not found: {path}") from error
        except json.JSONDecodeError as error:
            raise ValueError(f"Mock data file contains invalid JSON: {path}") from error

    def _write_json(self, filename: str, data: Any) -> None:
        path = self.data_dir / filename
        with path.open("w", encoding="utf-8") as data_file:
            json.dump(data, data_file, indent=2, ensure_ascii=False)
            data_file.write("\n")

    @staticmethod
    def _find_by_id(
        records: list[dict[str, str]], record_id: str, record_name: str
    ) -> dict[str, str]:
        for record in records:
            if record.get("id") == record_id:
                return record
        raise KeyError(f"Unknown {record_name} ID: {record_id}")

    @staticmethod
    def _next_event_id(events: list[dict[str, str]]) -> str:
        numbers = []
        for event in events:
            match = re.fullmatch(r"event-(\d+)", event.get("id", ""))
            if match:
                numbers.append(int(match.group(1)))
        return f"event-{max(numbers, default=0) + 1:03d}"

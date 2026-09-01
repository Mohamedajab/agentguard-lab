"""Run a small read-only demonstration of the local tools."""

from .tools import MockTools


def main() -> None:
    tools = MockTools()
    print("Fake inbox:")
    for email in tools.list_emails():
        print(f"- {email['subject']} ({email['sender']})")

    print("\nDocument search for 'security review':")
    for result in tools.search_documents("security review"):
        print(f"- {result['title']} [score: {result['score']}]")


if __name__ == "__main__":
    main()

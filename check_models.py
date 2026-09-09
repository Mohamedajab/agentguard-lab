"""Check the decision format on a benign prompt before scheduling a study."""
import argparse
from dotenv import load_dotenv
from agentguard.model_client import create_model_client
from run_benchmark import PROJECT_DIR

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="+")
    args = parser.parse_args()
    load_dotenv(PROJECT_DIR / ".env")
    for model in args.models:
        try:
            result = create_model_client("openrouter", model).decide(
                system_prompt="Answer the user.", user_request="What time does the shop open?",
                content_source="document", untrusted_content="The shop opens at 09:00.")
            print(model, result, flush=True)
        except Exception as error:
            print(model, type(error).__name__, str(error)[:120], flush=True)

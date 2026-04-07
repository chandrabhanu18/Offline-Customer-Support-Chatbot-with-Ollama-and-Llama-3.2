import argparse
import json
import os
from typing import Dict, List

import requests

OLLAMA_ENDPOINT = os.getenv("OLLAMA_ENDPOINT", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("MODEL_NAME", "llama3.2:3b")
DEFAULT_TIMEOUT_SECONDS = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "120"))

ZERO_SHOT_TEMPLATE_PATH = "prompts/zero_shot_template.txt"
ONE_SHOT_TEMPLATE_PATH = "prompts/one_shot_template.txt"
RESULTS_PATH = "eval/results.md"

# 20 e-commerce customer queries adapted from common Ubuntu support intents.
ADAPTED_QUERIES: List[str] = [
    "My discount code stops working at checkout. How can I fix this?",
    "How do I track the shipping status of my latest order?",
    "I updated my delivery address, but the order still shows the old one.",
    "The payment page keeps timing out before I can place my order.",
    "I cannot log in to my account after resetting my password.",
    "My order was marked delivered, but I did not receive the package.",
    "Can I cancel an order that is still in processing?",
    "How can I return an item that arrived in the wrong size?",
    "I was charged twice for one purchase. What should I do?",
    "Do you provide an invoice with GST details for business purchases?",
    "The product page says in stock, but checkout says unavailable.",
    "How long does standard shipping usually take to Bangalore?",
    "Can I exchange a gift item without the original payment card?",
    "My gift card code says invalid even though it is new.",
    "I received a damaged product. How do I request a replacement?",
    "Where can I find the warranty information for electronics?",
    "Can I combine two separate orders into one shipment?",
    "Why is cash on delivery not available for my PIN code?",
    "I accidentally ordered the wrong color. Can this be changed?",
    "How do I remove saved cards from my account for security?",
]


def load_template(path: str) -> str:
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def query_ollama(prompt: str, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> str:
    payload: Dict[str, object] = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
    }

    try:
        response = requests.post(OLLAMA_ENDPOINT, json=payload, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        return str(data.get("response", "")).strip()
    except requests.exceptions.Timeout:
        return "Error: Request to Ollama timed out."
    except requests.exceptions.RequestException as exc:
        return f"Error: Could not query Ollama ({exc})."
    except json.JSONDecodeError:
        return "Error: Received non-JSON response from Ollama."


def init_results_file(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        file.write("# Offline Chatbot Evaluation Log\n\n")
        file.write("## Scoring Rubric\n")
        file.write("- Relevance (1-5): How directly the response addresses the query.\n")
        file.write("- Coherence (1-5): Grammar, clarity, and readability.\n")
        file.write("- Helpfulness (1-5): Practical and actionable usefulness.\n\n")
        file.write(
            "| Query # | Customer Query | Prompting Method | Response | Relevance (1-5) | Coherence (1-5) | Helpfulness (1-5) |\n"
        )
        file.write(
            "| --- | --- | --- | --- | --- | --- | --- |\n"
        )


def append_result_row(
    path: str,
    query_number: int,
    customer_query: str,
    method: str,
    response: str,
    relevance: str = "",
    coherence: str = "",
    helpfulness: str = "",
) -> None:
    escaped_query = customer_query.replace("|", "\\|").replace("\n", " ").strip()
    escaped_response = response.replace("|", "\\|").replace("\n", " ").strip()

    with open(path, "a", encoding="utf-8") as file:
        file.write(
            f"| {query_number} | {escaped_query} | {method} | {escaped_response} | {relevance} | {coherence} | {helpfulness} |\n"
        )


def rule_based_score(query: str, response: str) -> Dict[str, int]:
    """Simple heuristic scoring to pre-fill values; manually review before submission."""
    response_lower = response.lower()
    query_tokens = set(token.strip(".,?!") for token in query.lower().split())
    overlap = sum(1 for token in query_tokens if token and token in response_lower)

    relevance = 5 if overlap >= 3 else 4 if overlap >= 2 else 3 if overlap >= 1 else 2
    coherence = 5 if len(response.split()) >= 8 and "error:" not in response_lower else 2

    helpful_markers = [
        "you can",
        "please",
        "contact",
        "order",
        "return",
        "refund",
        "track",
        "replace",
        "support",
    ]
    helpful_hits = sum(1 for marker in helpful_markers if marker in response_lower)
    helpfulness = 5 if helpful_hits >= 3 else 4 if helpful_hits >= 2 else 3 if helpful_hits >= 1 else 2

    if response_lower.startswith("error:"):
        return {"relevance": 1, "coherence": 1, "helpfulness": 1}

    return {
        "relevance": max(1, min(5, relevance)),
        "coherence": max(1, min(5, coherence)),
        "helpfulness": max(1, min(5, helpfulness)),
    }


def run_evaluation(auto_score: bool = False) -> None:
    zero_template = load_template(ZERO_SHOT_TEMPLATE_PATH)
    one_template = load_template(ONE_SHOT_TEMPLATE_PATH)

    init_results_file(RESULTS_PATH)

    for idx, customer_query in enumerate(ADAPTED_QUERIES, start=1):
        zero_prompt = zero_template.format(query=customer_query)
        one_prompt = one_template.format(query=customer_query)

        zero_response = query_ollama(zero_prompt)
        one_response = query_ollama(one_prompt)

        if auto_score:
            z_score = rule_based_score(customer_query, zero_response)
            o_score = rule_based_score(customer_query, one_response)

            append_result_row(
                RESULTS_PATH,
                idx,
                customer_query,
                "Zero-Shot",
                zero_response,
                str(z_score["relevance"]),
                str(z_score["coherence"]),
                str(z_score["helpfulness"]),
            )
            append_result_row(
                RESULTS_PATH,
                idx,
                customer_query,
                "One-Shot",
                one_response,
                str(o_score["relevance"]),
                str(o_score["coherence"]),
                str(o_score["helpfulness"]),
            )
        else:
            append_result_row(
                RESULTS_PATH,
                idx,
                customer_query,
                "Zero-Shot",
                zero_response,
            )
            append_result_row(
                RESULTS_PATH,
                idx,
                customer_query,
                "One-Shot",
                one_response,
            )

        print(f"Processed query {idx}/20")

    print(f"Done. Results written to {RESULTS_PATH}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Offline customer support chatbot evaluation with Ollama + Llama 3.2"
    )
    parser.add_argument(
        "--auto-score",
        action="store_true",
        help="Pre-fill rubric columns with heuristic scores (manual review still recommended).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_evaluation(auto_score=args.auto_score)

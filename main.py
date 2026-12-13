import os
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
from groq import APIConnectionError, APIStatusError, Groq, RateLimitError


load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("Setup error: GROQ_API_KEY is missing. Copy .env.example to .env and add your key.")
    raise SystemExit(1)

MODEL_NAME = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip() or "openai/gpt-oss-20b"
client = Groq(api_key=api_key)


def show_research_plan(question, context):
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "Create exactly 4 short numbered research steps for the user's question. Respect any additional context, especially country, currency, and year. Keep the whole plan under 100 words.",
            },
            {
                "role": "user",
                "content": f"Question: {question}\nAdditional context: {context or 'Not specified'}",
            },
        ],
        reasoning_effort="low",
        max_completion_tokens=500,
    )

    plan = response.choices[0].message.content
    if not plan:
        print("Groq returned an empty research plan. Try again after a short wait.")
        return None

    print("\nAI-generated research plan:")
    print(plan)
    return plan


def research_question(question, plan, context):
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "Research the question using browser search and follow the plan. Prefer official, primary sources. Keep the answer under 150 words. Put a search citation marker immediately after every factual claim, including every price in a table. Use at least two sources from different domains; if you cannot find two, state that clearly and do not claim the findings were cross-checked. For current prices, taxes, model names, availability, or release dates, include a claim only when a source explicitly supports it; never estimate or infer values. If the requested list is too broad to verify within the response, label it partial and say what is not covered. Separate confirmed findings, hypotheses, and unknowns when useful. Do not treat a lack of confirmed detections as proof that something does not exist or call a negative search conclusive. End with a Sources section listing only cited sources, using exact titles, full direct URLs, and original search citation IDs. Never invent a citation, URL, or value. If a direct URL is unavailable, say so instead of implying the source is linked.",
            },
            {
                "role": "user",
                "content": (
                    f"Question: {question}\n"
                    f"Additional context: {context or 'Not specified'}\n\n"
                    f"Research plan:\n{plan}"
                ),
            },
        ],
        tool_choice="required",
        tools=[{"type": "browser_search"}],
        reasoning_effort="low",
        max_completion_tokens=900,
    )

    choice = response.choices[0]
    return choice.message.content, choice.finish_reason


def align_source_numbers(summary):
    heading = "**Sources**"
    if heading not in summary:
        return summary

    report, source_section = summary.split(heading, maxsplit=1)
    aligned_lines = []

    for line in source_section.splitlines():
        source_ids = re.findall(r"[【〖](\d+)†L", line)
        numbered_source = re.match(r"^(\s*)\d+\.\s+(.*)$", line)

        if source_ids and numbered_source:
            line = f"{numbered_source.group(1)}{source_ids[0]}. {numbered_source.group(2)}"

        aligned_lines.append(line)

    return report + heading + "\n" + "\n".join(aligned_lines)


def warn_about_source_count(summary):
    """Warn about citation IDs and links missing from the Sources section."""
    heading = "**Sources**"
    parts = summary.split(heading, maxsplit=1)
    report = parts[0]
    source_section = parts[1] if len(parts) == 2 else ""
    source_ids = set(re.findall(r"[【〖](\d+)†L", report))
    listed_source_ids = set(re.findall(r"[【〖](\d+)†L", source_section))

    if len(source_ids) < 2:
        print("\nSource check: This report cites fewer than two distinct sources. "
              "Review the claims and sources before relying on it.")

    missing_source_ids = source_ids - listed_source_ids
    if missing_source_ids:
        missing_ids_text = ", ".join(sorted(missing_source_ids))
        print(f"Source check: Citation ID(s) {missing_ids_text} are missing from the Sources section.")

    urls = re.findall(r"https?://[^\s)<>【〖]+", source_section)
    normalized_urls = [url.rstrip(".,;]>") for url in urls]

    if not normalized_urls:
        print("Source check: The Sources section has no direct URLs to review.")

    if len(normalized_urls) != len(set(normalized_urls)):
        print("Source check: The Sources section repeats a URL. "
              "Check whether each listed source has its own correct link.")

    source_domains = set()
    for url in normalized_urls:
        domain = urlparse(url).netloc.lower()
        if domain.startswith("www."):
            domain = domain[4:]
        if domain:
            source_domains.add(domain)

    if len(source_domains) < 2:
        print("Source check: Fewer than two different source domains were found.")

    return not missing_source_ids and len(source_domains) >= 2


def save_report(question, context, plan, summary):
    """Save one completed research run as a timestamped Markdown file."""
    reports_folder = Path(__file__).parent / "reports"
    reports_folder.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    report_path = reports_folder / f"research_{timestamp}.md"
    report_text = (
        f"# Research Report\n\n"
        f"**Question:** {question}\n\n"
        f"**Additional context:** {context or 'Not specified'}\n\n"
        f"## Research Plan\n\n{plan}\n\n"
        f"## Cited Research Summary\n\n{summary}\n"
    )
    report_path.write_text(report_text, encoding="utf-8")
    print(f"\nSaved report to: {report_path}")


def main():
    question = input("What would you like to research? ").strip()

    if not question:
        print("Please enter a research question.")
        return

    context = input(
        "Optional context (country, currency, or year; press Enter to skip): "
    ).strip()

    try:
        plan = show_research_plan(question, context)
        if not plan:
            return

        approval = input("\nContinue with this research plan? (y/n): ").strip().lower()
        if approval not in {"y", "yes"}:
            print("Plan not approved. Stopping before web research.")
            return

        summary, finish_reason = research_question(question, plan, context)
    except RateLimitError as error:
        print("Groq's rate limit has been reached.")
        retry_match = re.search(
            r"try again in ([0-9]+(?:\.[0-9]+)?(?:h|m|s)(?:[0-9]+(?:\.[0-9]+)?(?:h|m|s))*)",
            str(error),
            flags=re.IGNORECASE,
        )
        if retry_match:
            print(f"Try again in {retry_match.group(1)}.")
        else:
            print("Check your Groq Console for the reset time and current limits.")
        return
    except APIConnectionError:
        print("Could not connect to Groq. Check your internet connection and try again.")
        return
    except APIStatusError as error:
        if error.status_code == 401:
            print("Groq rejected the API key. Check GROQ_API_KEY in your local .env file.")
        elif error.status_code == 403:
            print("Groq denied access to this model or tool. Check your account permissions.")
        elif error.status_code == 404:
            print("The Groq model or endpoint was not found. Check GROQ_MODEL in .env.")
        else:
            print(f"Groq returned an API error (HTTP {error.status_code}). Try again later.")
        return

    if not summary:
        print("Groq returned an empty research summary.")
        return

    summary = align_source_numbers(summary)
    sources_complete = warn_about_source_count(summary)

    print("\nCited research summary:")
    print(summary)

    if finish_reason == "length":
        print("\nGroq reached the output token limit. This response may be incomplete, so it cannot be saved.")
        return

    if not sources_complete:
        print("\nReport not saved because citation IDs or direct source URLs are missing.")
        return

    save_approval = input("\nSave this report after reviewing it? (y/n): ").strip().lower()
    if save_approval not in {"y", "yes"}:
        print("Report not saved. Review its claims and sources before relying on it.")
        return

    save_report(question, context, plan, summary)


if __name__ == "__main__":
    main()

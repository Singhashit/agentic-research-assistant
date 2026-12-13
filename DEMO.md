# Demo Walkthrough

Use this outline for a short screen recording or live project demo.

## Before recording

- Make sure Groq's API limit has reset and the app can make requests.
- Open VS Code with `README.md` and `main.py` available.
- Keep `.env` and its API key out of view. Never show or share the key.
- Close unrelated tabs and notifications.

## Demo steps

1. Introduce the project: it plans research, searches with Groq, checks citation structure, and asks for approval before saving.
2. In the terminal, run `python main.py`.
3. Enter: `How does photosynthesis work?`
4. Press Enter at the optional context prompt.
5. Read the research plan, then type `y` to approve it.
6. Show the cited summary and Sources section. Open the source links and check that they support the summary.
7. If the report has at least two source domains and its cited IDs are listed, type `y` at the save prompt. Otherwise, type `n` or show the app's save-block warning.
8. If saved, open the path printed by the app and show the Markdown report.

## Short narration

“This is my Agentic Research Assistant built with Python and Groq. It gathers optional context, creates a plan for me to approve, searches for sources, and drafts a cited summary. It checks the citation structure, but I still review the actual sources before saving. Reports are saved as Markdown files.”

Groq output and source availability can vary between runs. Do not present an unverified report as fact in the demo.

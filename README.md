# Agentic Research Assistant

A beginner-friendly command-line research assistant built with Python and Groq. Enter a question and the program asks an AI model to create a research plan, search the web, and draft a cited summary.

## Features

- Creates a four-step research plan for the question.
- Accepts optional country, currency, or year context for scoped research.
- Asks you to approve the plan before starting web research.
- Asks you to review the completed report before saving it.
- Uses Groq's browser search tool to research the topic.
- Organizes the response into findings, hypotheses, and unknowns.
- Warns when the report has fewer than two citation IDs or repeats a source URL.
- Blocks saving if a cited ID is missing from the Sources section, a URL is missing, or fewer than two source domains are listed.
- Warns and prevents saving when Groq reports that the response hit its output limit.
- Saves each completed report as a timestamped Markdown file in `reports/`.

## Workflow

```mermaid
flowchart TD
    A[Question and optional context] --> B[Groq creates a research plan]
    B --> C{Approve the plan?}
    C -- No --> Z[Stop]
    C -- Yes --> D[Groq searches and drafts a cited report]
    D --> E{Response and source structure complete?}
    E -- No --> F[Show warnings and stop before saving]
    E -- Yes --> G[Review the report]
    G --> H{Save the report?}
    H -- Yes --> I[Write a timestamped Markdown file]
    H -- No --> Z
```

For a guided screen-recording outline, see [DEMO.md](DEMO.md).
For a résumé and interview summary, see [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md).

## Requirements

- Python installed on your computer.
- A Groq account and API key with access to the model and browser search tool used by this project.
- Internet access when the program calls Groq.

## Setup on Windows PowerShell

Open PowerShell in the project folder and create a virtual environment:

```powershell
python -m venv .venv
```

Activate it for the current PowerShell session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Install the project dependencies:

```powershell
pip install -r requirements.txt
```

Copy the example environment file to `.env`:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with your Groq API key:

```text
GROQ_API_KEY=put_your_key_here
GROQ_MODEL=openai/gpt-oss-20b
```

Keep the API key private. The `.env` file is listed in `.gitignore` so Git does not include it in commits.
`GROQ_MODEL` is optional; it defaults to `openai/gpt-oss-20b`. Set it to a model ID available to your Groq account if you want to change models.

## Run

```powershell
python main.py
```

Enter a research question when prompted. After a successful run, the program prints the report and the path to its saved Markdown file.

## Project structure

```text
.
├── main.py              # Research workflow
├── requirements.txt     # Python packages
├── .env.example         # Safe template with a placeholder key
├── .env                 # Your local Groq API key (not committed)
└── reports/             # Generated reports (not committed)
```

## Citation limitations

The source checks are structural safeguards. They compare citation IDs with the Sources section and check for missing or repeated URLs and fewer than two source domains. They do not confirm that a source exists, that its URL is correct or active, or that it supports a particular claim. The model can also ignore instructions to keep answers short or avoid unsupported values. Review the linked sources before relying on a report.

Groq API requests can fail when account rate limits are reached. The program shows a retry interval when Groq includes one in its error; otherwise, check your Groq Console for the reset time.

## Troubleshooting

- If the app says `GROQ_API_KEY is missing`, copy `.env.example` to `.env` and add your key to the new file.
- If Groq reports a rate limit, wait for the retry interval shown by the app before running another request.
- If the app reports a connection, permission, model, or API-key error, follow its message and check the local `.env` or Groq account settings. Never share your API key.

# Project Overview

## Agentic Research Assistant

A Python command-line research assistant that uses Groq to plan web research and draft a cited summary, with user approval at key steps.

## Problem

Research questions often need a clear scope, a repeatable plan, and sources that can be reviewed. AI-generated answers can also contain unsupported details, so the user needs a chance to inspect the plan and report.

## How it works

1. The user enters a question and optional context such as country, currency, or year.
2. Groq creates a short research plan for the user to approve.
3. Groq's browser search tool gathers information and drafts a concise cited summary.
4. Python checks the citation IDs and source list structure, warns about source counts and repeated links, and rejects incomplete source lists or output-limit responses.
5. The user reviews the report and chooses whether to save it as a timestamped Markdown file.

## Technologies

- Python
- Groq Python SDK and browser search tool
- `python-dotenv` for local environment variables
- Markdown for saved reports and project documentation

## Design decisions

- Keep the first version as a command-line application to make the research flow easy to inspect.
- Require user approval before web research and before saving a report.
- Keep the model name configurable through `GROQ_MODEL`.
- Avoid additional search services and web frameworks in this version.

## Limitations

The source checks validate citation and URL structure, not whether a source is trustworthy or supports a claim. The model can return incorrect or outdated information. Review source pages before relying on a report. API use depends on Groq account access and rate limits.

## Résumé bullet

Built a Python-based agentic research assistant using Groq browser search, user-approved research plans, citation-structure checks, and timestamped Markdown report generation.

## Interview summary

“I built a command-line research assistant that takes a question and optional context, asks Groq to propose a plan, and waits for my approval before searching. It drafts a cited report, checks that citations and source links are structurally present, and asks before saving. The checks don’t prove that the sources support each claim, so I designed the workflow to keep source review with the user.”

# Contributing to Word Weather

Thanks for helping improve this project.

## Ways to Contribute

- report bugs
- request features
- improve documentation
- submit pull requests

## Before You Start

1. Read `README.md` and run the project locally.
2. Do not commit secrets.
3. Keep changes focused and small when possible.

## Bug Reports

Open an issue and include:

1. A clear title and summary
2. Steps to reproduce
3. Expected behavior
4. Actual behavior
5. Logs, traceback, or screenshots
6. Environment details (OS, Python version)

GitHub will prefill this structure when you choose the Bug report template.

## Feature/Improvement Requests

Open an issue and include:

1. Problem statement
2. Proposed change
3. Why it matters
4. Any alternatives considered

GitHub will prefill this structure when you choose the Feature request template.

## Development Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy env template:

```bash
copy .env.example .env
```

4. Update `.env` values (especially `NEWSDATA_API_KEY`).
5. Run migrations:

```bash
python manage.py migrate
```

6. Start server:

```bash
python manage.py runserver
```

## Pull Request Guidelines

1. Create a branch with a descriptive name.
2. Keep one concern per PR.
3. Update docs when behavior changes.
4. Add or update tests for code changes.
5. Use a clear PR description that includes:
   - what changed
   - why it changed
   - how it was tested
6. Link related issue(s).

GitHub will prefill a PR template to help with this checklist.

## Security

- Never commit `.env` or real API keys.
- If a secret is exposed, rotate it immediately.

## Code Style

- Follow existing project style and naming.
- Prefer readable code over clever code.
- Keep error messages actionable.

## Questions

If requirements are unclear, open an issue and ask before implementing a large change.

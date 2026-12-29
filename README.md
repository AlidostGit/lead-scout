# Lead Scout

A team of AI agents for [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) that finds local businesses with a weak online presence, checks the evidence, and builds an Excel file for you to review. It drafts pitches only for the leads you approve. It never contacts anyone.

## How it works

```mermaid
flowchart LR
  A[Intake] --> B[prospector]
  B --> C[site-auditor]
  B --> D[reputation-auditor]
  C --> E[verifier]
  D --> E
  E --> F[Excel]
  F --> G{You approve}
  G --> H[pitch-writer]
  H --> I[Follow-ups]
```

| Stage | What happens |
|---|---|
| Intake | Asks about your services, then the area, niche and number of leads |
| `prospector` | Finds real, open businesses |
| `site-auditor` | Checks websites, booking and contact options |
| `reputation-auditor` | Checks listings, activity and review themes |
| `verifier` | Tries to disprove each finding, then scores the lead |
| Script | Builds `leads.xlsx` |
| **You** | Choose who to contact |
| `pitch-writer` | Drafts a pitch and a follow-up for approved leads |

## What makes a finding count

- A verified problem needs a source link, what was seen and the date checked.
- A site that blocks automated tools is marked "Not verified", not broken.
- A review theme needs at least two separate reviews.

## Requirements

- Claude Code, with a plan or API key that can run it
- Python 3.9 or later
- On Windows, [Git for Windows](https://git-scm.com/downloads/win). Its Git Bash runs the scripts.

## Setup

```bash
git clone https://github.com/AlidostGit/lead-scout.git
cd lead-scout
```

Mac or Linux:

```bash
bash setup.sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

Then start `claude` in the folder, accept the trust prompt and type `/find-leads`.

## Commands

- `/find-leads` runs from intake to the Excel file, and resumes unfinished runs.
- `/write-pitches contact L001 and L004, exclude L002` drafts pitches.
- `/follow-up I emailed L001 today` records what happened and shows what is due.

## Try the Excel step with demo data

All businesses in the demo are made up.

```bash
mkdir -p runs
cp -R examples/demo-run runs/demo
bash scripts/run.sh workbook.py build runs/demo
```

On Windows, run these in Git Bash.

## Before you use it

- `.claude/settings.json` lets the agents search, open web pages and run the two scripts without asking. Remove lines there to approve each one yourself.
- Agents run in parallel and use more of your plan than a normal chat. Start with 5 to 10 leads.
- Google reviews are hard to read through web search, so expect some "Not verified" results.
- Check the cold-outreach and data protection rules of the country you target.
- Your profile and leads are saved in `data/` and `runs/`, which git ignores.

## Status

The Excel step is tested on Linux and Windows with the demo data. A Chrome extension version is planned.

## License

[MIT](LICENSE)

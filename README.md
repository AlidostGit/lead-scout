# Lead Scout: agentic workflow for Claude Code

A team of agents that finds businesses with weak digital presence, checks the evidence, and builds an Excel for you to review. It writes pitches only for the leads you approve.

## Set up on a Mac

You need Claude Code and Python 3.9 or later.

1. Double-click `lead-scout-workflow.zip` in Downloads to unzip it. Move the folder wherever you like.
2. In Terminal, go to the folder and run the setup once:

   ```bash
   cd ~/Downloads/lead-scout-workflow
   bash setup.sh
   ```

3. Start Claude Code **in that folder**, and accept the trust prompt:

   ```bash
   claude
   ```

4. Type `/find-leads`

## The workflow

| Stage | Who does it |
|---|---|
| Asks about your portfolio, country, area and niche | Main Claude |
| Finds real businesses, chains and franchises included | `prospector` |
| Checks websites, booking and contact options | `site-auditor` |
| Checks listings, activity and review themes | `reputation-auditor` |
| Tries to disprove every finding, then scores | `verifier` |
| Builds the Excel | Script |
| **Chooses who to contact and who to exclude** | **You** |
| Writes pitches for approved leads of any category | `pitch-writer` |

## Commands

- `/find-leads`: from questions to Excel. It can also continue an unfinished run.
- `/write-pitches`: for example `/write-pitches contact L001 and L004, exclude L002`
- `/follow-up`: for example `/follow-up I emailed L001 today`

Results are in `runs/`. Nothing is ever sent to a business.

## Good to know

- **Permissions:** `.claude/settings.json` lets the agents search, open web pages and run the two scripts without asking each time. Remove lines there if you prefer to approve each one.
- **Usage:** several agents run in parallel, so a run uses more of your Claude plan than a normal chat. Start with 5 to 10 leads.
- **Google reviews** are hard to read through web search alone, so some items may say "Not verified". A maps or browser tool gives better data. If you connect one to Claude Code, add its tool name to the `tools:` line in `prospector.md` and `reputation-auditor.md`.
- Save and close the Excel before running a command that updates it. Each update keeps the previous version as `leads.backup.xlsx`.
- "No website found" means the searches found none. Check quickly before you pitch.
- Check the cold-outreach rules of the country you are targeting.

## Change how it works

Edit the files in `.claude/agents/` to change an agent, `.claude/commands/` to change the steps, and `score()` in `scripts/workbook.py` to change the scoring. If you change the scoring, update `docs/formats.md` too.

`examples/demo-run/` holds made-up data. To try the Excel step:

```bash
cp -R examples/demo-run runs/demo
.venv/bin/python scripts/workbook.py build runs/demo
```

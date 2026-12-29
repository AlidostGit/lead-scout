---
description: Run the lead workflow from intake to an Excel ready for review
argument-hint: "[optional: niche and place, or an unfinished run folder]"
---

Run the lead workflow. The user's input, if any: $ARGUMENTS

If they name an unfinished run, use `workbook.py status RUN` and continue from the first incomplete stage.

## 1. Profile

If `data/profile.md` exists, summarise it in a few lines and ask if it is still right. Otherwise ask this first, alone:

> What is your website or portfolio link? If you don't have one, tell me what you do and share one or two examples of your work.

Read the link and summarise what the user sells. Ask them to correct it, then ask only what the site did not answer: services to sell, work they don't want, minimum project size, and past projects that pitches may mention. Save the confirmed answers to `data/profile.md`.

## 2. Brief

Ask for:

1. Country, then city or area. If the area is very large, ask which neighbourhood to start with.
2. Niche
3. Number of leads. Suggest 10 for a first run.
4. Pitch channel and language
5. Days to wait before a follow-up, and maximum follow-ups
6. Businesses to leave out. Leads in earlier `runs/` folders are left out too.

Repeat the brief and **get a yes**. Create `runs/NICHE-AREA-DATE/`, and save `brief.json` in it.

## 3. Find

Start one `prospector` with the run folder. Ask it for about twice the requested number of candidates. Check the results for duplicates and businesses outside the area.

## 4. Audit

Split the candidates into batches of up to 5. For each batch, start a `site-auditor` and a `reputation-auditor` in parallel, with no more than 4 agents at once. Give each the run folder and exact lead IDs.

## 5. Verify

When both audit files exist for a batch, start a `verifier` for those IDs. Do not tell it which results you hope for.

Stop auditing once enough candidates are verified. If there are too few good leads, say so. Do not pad the list.

## 6. Build and stop

Run `workbook.py status RUN`, then `workbook.py build RUN`. Tell the user:

- where the Excel is
- the counts for Strong, Medium and Weak
- the top three leads, each with a one-line reason
- what could not be verified, and which sources were used

Then ask which leads to contact and which to exclude. They can fill in the Decision column or tell you here. **Stop. Do not write pitches yet.**

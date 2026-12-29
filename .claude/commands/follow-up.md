---
description: Record replies and see which leads are due a follow-up
argument-hint: "[run folder] [what happened, e.g. I emailed L001 today]"
---

Input: $ARGUMENTS

1. Find the run. If more than one could be meant, ask.
2. Record only what the user reports. Never assume a message was sent.
   - First message sent: `log RUN L001 --status Contacted --date YYYY-MM-DD`
   - Follow-up sent: `log RUN L001 --followup --date YYYY-MM-DD`
   - Reply: `log RUN L001 --status Replied --reply "short summary"`
3. Run `workbook.py due RUN`.
4. For each lead that is due, show its saved follow-up draft. For a second or later follow-up, have `pitch-writer` draft a new one.
5. For a reply, draft a response for approval.
6. If someone declines or opts out, set `Do not contact` and draft nothing more for them.
7. Once there are enough replies to compare, show which problems and pitches got responses.

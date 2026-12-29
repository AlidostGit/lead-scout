---
description: Write pitches for the leads you approved
argument-hint: "[run folder] [e.g. contact L001 L004, exclude L002]"
---

Input: $ARGUMENTS

1. Find the run. If more than one could be meant, ask.
2. If the user gave choices in words, record them with `workbook.py decide`. Then run `workbook.py decisions RUN` to read all choices, including those typed into the Excel.
3. If no lead is marked Contact, ask which ones to contact and stop.
4. Start one `pitch-writer` with the run folder and the approved IDs. Strong, Medium and Weak leads are all allowed.
5. Compare each pitch with that lead's `.final.json`. Send back any pitch with an unsupported claim.
6. Run `workbook.py pitches RUN`.
7. Look up the target country's current cold-outreach rules. Give a short note with an official source, and say it is not legal advice.
8. Show the pitches and ask for changes. Remind the user to send them individually and tell you when they have.

# File formats

Dates are YYYY-MM-DD. Leave unknown text as `""`. Working samples are in `examples/demo-run/` (all businesses there are made up).

## brief.json

```json
{"country": "", "area": "", "niche": "", "lead_count": 10,
 "channel": "email", "language": "English",
 "followup_days": 5, "max_followups": 2, "exclude": []}
```

These values are placeholders. Use the user's answers.

## candidates.json

```json
[{"id": "L001", "business": "", "area": "", "address": "", "website": "",
  "phone": "", "email": "", "source": "https://..."}]
```

## Problem

Used in all audit files:

```json
{"type": "No website found", "severity": "major", "status": "Verified",
 "seen": "What was seen, including the checks made",
 "source": "https://...", "checked": "2027-01-05"}
```

- `type`: `No website found`, `Old or broken website`, `No online booking or enquiry`, `Weak Google or social presence`, `Bad reviews (tech or management)`
- `severity`: `major` or `minor`
- `status`: `Verified`, `Isolated complaint` or `Not verified`

For `No website found`, use the listing or search page checked as the source.

## audits/ID.site.json

```json
{"id": "L001", "website": "", "phone": "", "email": "", "contact_form": "", "problems": []}
```

## audits/ID.reputation.json

```json
{"id": "L001", "type": "Independent", "activity": [{"seen": "", "date": "", "source": ""}], "problems": []}
```

## audits/ID.final.json

```json
{"id": "L001", "reject": "", "type": "Independent", "website": "", "phone": "", "email": "",
 "problems": [], "active": 18, "active_reason": "", "fit": 18, "fit_reason": "",
 "contact": 18, "contact_reason": "", "suggested_service": ""}
```

`type` here is `Independent`, `Chain`, `Franchise` or `Not verified`.

## pitches.json

```json
[{"id": "L001", "channel": "email", "subject": "", "pitch": "", "followup": ""}]
```

## Scoring (done by the script)

Digital problems: no verified problem 0, one minor 10, one major or 2+ minor 18, 2+ major 25. Add `active`, `fit` and `contact` for a total out of 100.

- **Strong**: 70+, a verified major problem, and 18+ on the other three
- **Medium**: 45 to 69, or 70+ that misses a Strong condition
- **Weak**: below 45

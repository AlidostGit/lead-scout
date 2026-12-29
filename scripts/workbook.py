"""Build and update a run's leads.xlsx. Run with --help for commands."""
import argparse
import json
import shutil
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

PROBLEMS = ["No website found", "Old or broken website", "No online booking or enquiry",
            "Weak Google or social presence", "Bad reviews (tech or management)"]
TYPES = ["Independent", "Chain", "Franchise", "Not verified"]
CHECKS = ["Verified", "Isolated complaint", "Not verified"]
DECISIONS = ["Contact", "Exclude", "Later"]
STATUSES = ["Not contacted", "Contacted", "Replied", "Meeting booked", "Won", "Lost", "Do not contact"]
FILLS = {"Strong": "C6E7CE", "Medium": "FFE8A3", "Weak": "E3E3E3"}

LEADS = [("ID", 8), ("Decision", 12), ("Category", 11), ("Score", 8), ("Business", 30), ("Type", 14),
         ("Main problem", 32), ("What was seen", 50), ("Suggested service", 28), ("Area", 18),
         ("Website", 32), ("Phone", 18), ("Email", 28), ("Address", 34), ("All verified problems", 40),
         ("Problems /25", 13), ("Active /25", 11), ("Fit /25", 9), ("Contact /25", 12),
         ("Why these scores", 55), ("Your notes", 30)]
EVIDENCE = [("ID", 8), ("Business", 30), ("Problem", 34), ("Severity", 11), ("Status", 18),
            ("What was seen", 60), ("Source", 45), ("Checked", 13)]
PITCHES = [("ID", 8), ("Business", 30), ("Category", 11), ("Channel", 14), ("Subject", 34),
           ("Pitch", 75), ("Follow-up", 60)]
FOLLOW = [("ID", 8), ("Business", 30), ("Category", 11), ("Status", 16), ("First contact", 14),
          ("Last contact", 14), ("Follow-ups sent", 15), ("Next follow-up", 15),
          ("Reply summary", 40), ("Next action", 30), ("Notes", 30)]


def fail(message):
    sys.exit("ERROR: " + message)


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail("%s is missing" % path)
    except json.JSONDecodeError as e:
        fail("%s is not valid JSON: %s" % (path, e))


def put(ws, row, col, value):
    """Write a value. Text is always stored as text, so scraped content can't run as a formula."""
    cell = ws.cell(row, col)
    cell.value = value
    if isinstance(value, str):
        cell.data_type = "s"
        if value[:1] in "=+-@" and value:
            cell.quotePrefix = True
    elif isinstance(value, (date, datetime)):
        cell.number_format = "yyyy-mm-dd"
    cell.alignment = Alignment(vertical="top", wrap_text=True)
    return cell


def sheet(wb, name, columns):
    ws = wb.create_sheet(name)
    for i, (title, width) in enumerate(columns, 1):
        c = put(ws, 1, i, title)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F3A4D")
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.freeze_panes = "A2"
    return ws


def dropdown(ws, column, options, rows):
    dv = DataValidation(type="list", formula1='"%s"' % ",".join(options), allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("%s2:%s%d" % (column, column, max(rows + 1, 2)))


def col(ws, title):
    for c in ws[1]:
        if c.value == title:
            return c.column
    fail("Column '%s' is missing from sheet '%s'" % (title, ws.title))


def rows_by_id(ws):
    idc = col(ws, "ID")
    return {str(ws.cell(r, idc).value).strip(): r for r in range(2, ws.max_row + 1) if ws.cell(r, idc).value}


def check_final(d, lead_id):
    errors = []
    if d.get("id") != lead_id:
        errors.append("id does not match the file name")
    if d.get("type") not in TYPES:
        errors.append("type must be one of %s" % TYPES)
    for f in ("active", "fit", "contact"):
        if d.get(f) not in (0, 10, 18, 25) or isinstance(d.get(f), bool):
            errors.append("%s must be 0, 10, 18 or 25" % f)
        if not d.get(f + "_reason"):
            errors.append("%s_reason is empty" % f)
    for i, p in enumerate(d.get("problems", []), 1):
        if p.get("type") not in PROBLEMS:
            errors.append("problem %d: unknown type %r" % (i, p.get("type")))
        if p.get("severity") not in ("major", "minor"):
            errors.append("problem %d: severity must be major or minor" % i)
        if p.get("status") not in CHECKS:
            errors.append("problem %d: status must be one of %s" % (i, CHECKS))
        if p.get("status") == "Verified":
            if not str(p.get("source", "")).startswith(("http://", "https://")):
                errors.append("problem %d: a verified problem needs a source link" % i)
            if not p.get("seen"):
                errors.append("problem %d: a verified problem needs what was seen" % i)
            try:
                date.fromisoformat(p.get("checked", ""))
            except (TypeError, ValueError):
                errors.append("problem %d: checked must be a YYYY-MM-DD date" % i)
    return errors


def score(d):
    verified = [p for p in d.get("problems", []) if p["status"] == "Verified"]
    major = sum(p["severity"] == "major" for p in verified)
    minor = len(verified) - major
    digital = 25 if major >= 2 else 18 if major or minor >= 2 else 10 if minor else 0
    total = digital + d["active"] + d["fit"] + d["contact"]
    if total >= 70 and major and min(d["active"], d["fit"], d["contact"]) >= 18:
        category = "Strong"
    else:
        category = "Medium" if total >= 45 else "Weak"
    verified.sort(key=lambda p: p["severity"] != "major")
    return digital, total, category, verified


def book(run):
    return run / "leads.xlsx"


def open_book(run):
    if not book(run).exists():
        fail("%s does not exist. Build it first." % book(run))
    return load_workbook(book(run))


def save(wb, run):
    path = book(run)
    if (run / "~$leads.xlsx").exists():
        fail("leads.xlsx is open in Excel. Save and close it, then try again.")
    if path.exists():
        shutil.copy2(path, run / "leads.backup.xlsx")
    wb.save(path)


def cmd_status(run, args):
    cands = read_json(run / "candidates.json")
    counts = Counter()
    for c in cands:
        done = [k for k in ("site", "reputation", "final") if (run / "audits" / ("%s.%s.json" % (c["id"], k))).exists()]
        counts.update(done)
        print("%s  %-35s %s" % (c["id"], c["business"][:35], ", ".join(done) or "waiting"))
    print("\n%d candidates | site %d | reputation %d | verified %d | Excel %s" % (
        len(cands), counts["site"], counts["reputation"], counts["final"], "built" if book(run).exists() else "not built"))


def cmd_build(run, args):
    if book(run).exists() and not args.force:
        fail("leads.xlsx already exists and may hold your decisions. Use --force to replace it (a backup is kept).")
    brief, cands = read_json(run / "brief.json"), read_json(run / "candidates.json")
    for f in ("country", "area", "niche", "followup_days", "max_followups"):
        if brief.get(f) in (None, ""):
            fail("brief.json has no %s. Ask the user." % f)
    for f in ("followup_days", "max_followups"):
        if type(brief[f]) is not int or brief[f] < 0:
            fail("brief.json: %s must be a whole number" % f)
    ids = [c.get("id") for c in cands]
    if len(set(ids)) != len(ids) or not all(ids):
        fail("candidates.json has missing or repeated IDs")

    leads, rejected, pending, errors = [], [], [], []
    for c in cands:
        path = run / "audits" / ("%s.final.json" % c["id"])
        if not path.exists():
            pending.append(c["id"])
            continue
        d = read_json(path)
        if d.get("reject"):
            rejected.append("%s %s: %s" % (c["id"], c["business"], d["reject"]))
            continue
        problems = check_final(d, c["id"])
        if problems:
            errors += ["%s: %s" % (c["id"], e) for e in problems]
        else:
            leads.append((c, d) + score(d))
    if errors:
        fail("fix these first:\n  " + "\n  ".join(errors))
    if not leads:
        fail("no verified leads to put in the workbook")
    leads.sort(key=lambda x: (["Strong", "Medium", "Weak"].index(x[4]), -x[3], x[0]["id"]))

    wb = Workbook()
    wb.remove(wb.active)
    summary = wb.create_sheet("Summary")
    ws, ev = sheet(wb, "Leads", LEADS), sheet(wb, "Evidence", EVIDENCE)
    sheet(wb, "Pitches", PITCHES)
    fu = sheet(wb, "Follow-ups", FOLLOW)

    for r, (c, d, digital, total, category, verified) in enumerate(leads, 2):
        top = verified[0] if verified else None
        why = "Active: %s\nFit: %s\nContact: %s" % (d["active_reason"], d["fit_reason"], d["contact_reason"])
        values = [c["id"], None, category, total, c["business"], d["type"],
                  top["type"] if top else "None verified", top["seen"] if top else "",
                  d.get("suggested_service", ""), c.get("area", ""), d.get("website") or c.get("website", ""),
                  d.get("phone") or c.get("phone", ""), d.get("email") or c.get("email", ""), c.get("address", ""),
                  "\n".join(p["type"] for p in verified), digital, d["active"], d["fit"], d["contact"], why, None]
        for i, v in enumerate(values, 1):
            put(ws, r, i, v)
        ws.cell(r, 3).fill = PatternFill("solid", fgColor=FILLS[category])
        for p in d.get("problems", []):
            er = ev.max_row + 1
            for i, v in enumerate([c["id"], c["business"], p["type"], p["severity"], p["status"],
                                   p.get("seen", ""), p.get("source", ""), p.get("checked", "")], 1):
                put(ev, er, i, v)
    dropdown(ws, "B", DECISIONS, len(leads))
    ws.freeze_panes = "F2"
    ws.auto_filter.ref, ev.auto_filter.ref = ws.dimensions, ev.dimensions

    counts = Counter(x[4] for x in leads)
    common = Counter(p["type"] for x in leads for p in x[5])
    lines = [("Lead Scout", ""), ("Niche", brief["niche"]), ("Area", "%s, %s" % (brief["area"], brief["country"])),
             ("Built", date.today()), ("Strong", counts["Strong"]), ("Medium", counts["Medium"]), ("Weak", counts["Weak"]),
             ("Days before follow-up", brief["followup_days"]), ("Maximum follow-ups", brief["max_followups"]),
             ("Commonest problems", "\n".join("%s: %d" % x for x in common.most_common()) or "None verified"),
             ("Strong means", "70+ out of 100, a verified major problem, and 18+ for active, fit and contact"),
             ("Medium means", "45 to 69, or 70+ but missing a Strong condition"), ("Weak means", "Below 45"),
             ("Rejected", "\n".join(rejected) or "None"), ("Not finished", ", ".join(pending) or "None"),
             ("What to do next", "Open the Leads sheet. In the Decision column choose Contact, Exclude or Later. "
              "Save, close the file, then run /write-pitches.")]
    for r, (k, v) in enumerate(lines, 1):
        put(summary, r, 1, k).font = Font(bold=True, size=16 if r == 1 else 11)
        put(summary, r, 2, v).alignment = Alignment(vertical="top", horizontal="left", wrap_text=True)
    summary.column_dimensions["A"].width, summary.column_dimensions["B"].width = 26, 80
    dropdown(fu, "D", STATUSES, len(leads))
    save(wb, run)
    print("Built %s\nStrong %d | Medium %d | Weak %d | Rejected %d | Not finished %d" % (
        book(run), counts["Strong"], counts["Medium"], counts["Weak"], len(rejected), len(pending)))


def get_decisions(wb):
    ws = wb["Leads"]
    dc = col(ws, "Decision")
    out = {}
    for lead_id, r in rows_by_id(ws).items():
        v = str(ws.cell(r, dc).value or "").strip().capitalize()
        if v and v not in DECISIONS:
            fail("%s has the decision '%s'. Use Contact, Exclude or Later." % (lead_id, v))
        out[lead_id] = v
    return out


def cmd_decide(run, args):
    wb = open_book(run)
    ws = wb["Leads"]
    rows, dc, chosen = rows_by_id(ws), col(ws, "Decision"), {}
    for word, ids in (("Contact", args.contact), ("Exclude", args.exclude), ("Later", args.later)):
        for lead_id in ids or []:
            lead_id = lead_id.upper().strip(",")
            if lead_id not in rows:
                fail("%s is not in the workbook" % lead_id)
            if lead_id in chosen:
                fail("%s was given two decisions" % lead_id)
            chosen[lead_id] = word
    if not chosen:
        fail("give at least one of --contact, --exclude or --later")
    for lead_id, word in chosen.items():
        put(ws, rows[lead_id], dc, word)
    save(wb, run)
    print("Saved: " + ", ".join("%s %s" % x for x in chosen.items()))


def cmd_decisions(run, args):
    found = get_decisions(open_book(run))
    for word in DECISIONS + [""]:
        print("%s: %s" % (word or "Undecided", ", ".join(k for k, v in found.items() if v == word) or "none"))


def cmd_pitches(run, args):
    wb = open_book(run)
    decisions, items = get_decisions(wb), read_json(run / "pitches.json")
    leads, ps, fu = wb["Leads"], wb["Pitches"], wb["Follow-ups"]
    lead_rows, seen = rows_by_id(leads), set()
    for p in items:
        i = p.get("id")
        if i not in lead_rows:
            fail("%s is not in the workbook" % i)
        if i in seen:
            fail("%s appears twice in pitches.json" % i)
        seen.add(i)
        if not p.get("pitch") or not p.get("followup"):
            fail("%s needs both a pitch and a followup" % i)
    skipped = [p["id"] for p in items if decisions[p["id"]] != "Contact"]
    items = [p for p in items if p["id"] not in skipped]
    for p in items:
        i, lr = p["id"], lead_rows[p["id"]]
        name, category = leads.cell(lr, col(leads, "Business")).value, leads.cell(lr, col(leads, "Category")).value
        r = rows_by_id(ps).get(i, ps.max_row + 1)
        for c, v in enumerate([i, name, category, p.get("channel", ""), p.get("subject", ""), p["pitch"], p["followup"]], 1):
            put(ps, r, c, v)
        if i not in rows_by_id(fu):
            r = fu.max_row + 1
            for c, v in enumerate([i, name, category, "Not contacted", None, None, 0, None, None, "Send first message", None], 1):
                put(fu, r, c, v)
        words = len(p["pitch"].split())
        if not 60 <= words <= 110:
            print("Note: %s pitch is %d words (target 60 to 110)" % (i, words))
    save(wb, run)
    missing = [k for k, v in decisions.items() if v == "Contact" and k not in seen]
    print("Added %d pitches" % len(items))
    if skipped:
        print("Skipped, not marked Contact: " + ", ".join(skipped))
    if missing:
        print("Still need a pitch: " + ", ".join(missing))


def setting(wb, name):
    for k, v in wb["Summary"].iter_rows(max_col=2, values_only=True):
        if k == name:
            return int(v)
    fail("'%s' is missing from the Summary sheet" % name)


def as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date) or not value:
        return value or None
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError:
        fail("'%s' is not a YYYY-MM-DD date" % value)


def next_due(wb, status, last, sent):
    if status != "Contacted" or not last or sent >= setting(wb, "Maximum follow-ups"):
        return None
    return last + timedelta(days=setting(wb, "Days before follow-up"))


def cmd_log(run, args):
    wb = open_book(run)
    ws = wb["Follow-ups"]
    lead_id = args.id.upper()
    r = rows_by_id(ws).get(lead_id)
    if not r:
        fail("%s is not on the Follow-ups sheet. Only leads with a pitch are listed." % lead_id)
    if not (args.status or args.followup or args.reply or args.note):
        fail("nothing to record")

    def cell(title):
        return ws.cell(r, col(ws, title))

    when = as_date(args.date) or date.today()
    if args.followup:
        if cell("Status").value != "Contacted":
            fail("%s has the status '%s', so a follow-up can't be recorded" % (lead_id, cell("Status").value))
        cell("Follow-ups sent").value = int(cell("Follow-ups sent").value or 0) + 1
        put(ws, r, col(ws, "Last contact"), when)
    if args.status:
        put(ws, r, col(ws, "Status"), args.status)
        if args.status == "Contacted" and not cell("First contact").value:
            put(ws, r, col(ws, "First contact"), when)
            put(ws, r, col(ws, "Last contact"), when)
    if args.reply:
        put(ws, r, col(ws, "Reply summary"), args.reply)
    if args.note:
        put(ws, r, col(ws, "Notes"), args.note)
    status, sent = cell("Status").value, int(cell("Follow-ups sent").value or 0)
    due = next_due(wb, status, as_date(cell("Last contact").value), sent)
    put(ws, r, col(ws, "Next follow-up"), due)
    action = {"Not contacted": "Send first message", "Contacted": "Follow up" if due else "No more follow-ups",
              "Replied": "Answer the reply", "Meeting booked": "Prepare for the meeting"}.get(status, "None")
    put(ws, r, col(ws, "Next action"), action)
    save(wb, run)
    print("%s: %s%s" % (lead_id, status, " | next follow-up %s" % due if due else ""))


def cmd_due(run, args):
    wb = open_book(run)
    ws, today = wb["Follow-ups"], as_date(args.date) or date.today()
    found = False
    for lead_id, r in rows_by_id(ws).items():
        status = ws.cell(r, col(ws, "Status")).value
        due = next_due(wb, status, as_date(ws.cell(r, col(ws, "Last contact")).value),
                       int(ws.cell(r, col(ws, "Follow-ups sent")).value or 0))
        if (due and due <= today) or status == "Replied":
            found = True
            print("%s  %s  %s" % (lead_id, ws.cell(r, col(ws, "Business")).value,
                                  "replied, needs an answer" if status == "Replied" else "follow-up due %s" % due))
    if not found:
        print("Nothing due on %s" % today)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    cmds = {}
    for name, fn in (("status", cmd_status), ("build", cmd_build), ("decide", cmd_decide), ("decisions", cmd_decisions),
                     ("pitches", cmd_pitches), ("log", cmd_log), ("due", cmd_due)):
        cmds[name] = sub.add_parser(name)
        cmds[name].add_argument("run", type=Path)
        cmds[name].set_defaults(fn=fn)
    cmds["build"].add_argument("--force", action="store_true")
    for flag in ("--contact", "--exclude", "--later"):
        cmds["decide"].add_argument(flag, nargs="+")
    cmds["log"].add_argument("id")
    cmds["log"].add_argument("--status", choices=STATUSES)
    cmds["log"].add_argument("--followup", action="store_true")
    for flag in ("--date", "--reply", "--note"):
        cmds["log"].add_argument(flag)
    cmds["due"].add_argument("--date")
    args = ap.parse_args()
    if not args.run.is_dir():
        fail("%s is not a folder" % args.run)
    args.fn(args.run, args)


if __name__ == "__main__":
    main()

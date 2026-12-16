"""Executes the manual-test steps M2, M3, M4 and M7 of docs/MANUAL_TESTING.md against the real CLI.

The script types the inputs of each step into the application (through ConsoleView's injectable
input function) and records exactly what the program prints. It then checks the expected result of the
step and writes Actual / Result into the tables of MANUAL_TESTING.md.
Run from the project root:   python docs/manual_run/run_manual_checks.py
"""
import re
import sys
from collections import defaultdict, deque
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from main import build_app                      # noqa: E402
from paa.views.console_view import ConsoleView  # noqa: E402

SIGNUP = ["1", "Sara Ali", "sara@test.com", "Passw0rd1", "2", "sara@test.com", "Passw0rd1"]
MENU_LINE = re.compile(r"^\s*\d+\.\s|^==|^\s*$")


def run_session(steps):
    """steps: list of (step_id, [inputs]). Returns {step_id: [printed lines]}."""
    queue = deque((sid, line) for sid, lines in steps for line in lines)
    out, state = defaultdict(list), {"cur": "setup"}

    def input_fn(prompt=""):
        if not queue:
            raise EOFError
        state["cur"], line = queue.popleft()
        return line

    app = build_app(":memory:", ConsoleView(input_fn, lambda t: out[state["cur"]].append(t)))
    try:
        app.run()
    except EOFError:
        pass
    return out


def summarize(lines, show=None, limit=230):
    keep = []
    for raw in lines:
        for l in str(raw).splitlines():
            l = l.strip()
            if not l or MENU_LINE.match(l) or l.startswith(("Personal Assistant", "########")):
                continue
            if show and not re.search(show, l):
                continue
            keep.append(l)
    text = " / ".join(keep).replace("|", "/")
    return text if len(text) <= limit else text[:limit - 3] + "..."


def before(text, marker):
    return text.split(marker)[0]


def after(text, marker):
    return text.split(marker, 1)[1] if marker in text else ""


results = {}   # step_id -> (actual, passed)


def evaluate(out, checks, shows):
    for sid, check in checks.items():
        text = "\n".join(out.get(sid, []))
        results[sid] = (summarize(out.get(sid, []), shows.get(sid)), bool(check(text)))


# ------------------------------------------------------------------ M2 Appointments
def m2():
    steps = [("setup", SIGNUP),
             ("M2-1", ["3", "2", "Team Sync", "2027-03-12", "09:00", "10:00", "", ""]),
             ("M2-2", ["2", "Call", "2027-03-12", "15:00", "14:00", "", ""]),
             ("M2-3", ["2", "Review", "2027-03-12", "09:30", "10:30", "", "", "n"]),
             ("M2-4", ["2", "Review", "2027-03-12", "09:30", "10:30", "", "", "y"]),
             ("M2-5", ["2", "Lunch", "2027-03-12", "13:00", "14:00", "", "",
                       "2", "Brunch", "2027-03-10", "08:00", "09:00", "", "", "1"]),
             ("M2-6", ["3", "4", "Lunch with Omar", "", "", "", "", "", "1"]),
             ("M2-7", ["3", "4", "", "", "09:30", "10:30", "", "", "n", "1"]),
             ("M2-8", ["4", "4", "n", "1", "4", "4", "y", "1"])]
    out = run_session(steps)
    checks = {
        "M2-1": lambda t: "Saved" in t,
        "M2-2": lambda t: "[end_time]" in t,
        "M2-3": lambda t: "Team Sync" in t and "Warning" in t and "Cancelled" in t,
        "M2-4": lambda t: "Warning" in t and "ok Saved" in t,
        "M2-5": lambda t: "Call" not in t and 0 <= t.find("Brunch") < t.find("Team Sync") < t.find("Review") < t.find("Lunch"),
        "M2-6": lambda t: "ok Saved" in t and "Lunch with Omar" in t,
        "M2-7": lambda t: "Warning" in t and "Cancelled" in t and "13:00-14:00  Lunch with Omar" in t,
        "M2-8": lambda t: "Lunch with Omar" in before(t, "ok Deleted") and "Lunch with Omar" not in after(t, "ok Deleted") and "ok Deleted" in t,
    }
    evaluate(out, checks, {"M2-5": r"^2027|Saved", "M2-6": r"^2027|Saved", "M2-7": r"^2027|Warning|Cancelled",
                           "M2-8": r"^2027|Deleted"})
    return out


# ------------------------------------------------------------------ M3 Tasks
def m3():
    steps = [("setup", SIGNUP + ["3", "2", "Team Sync", "2027-03-12", "09:00", "10:00", "", "", "0"]),
             ("M3-1", ["4", "2", "Write report", "2027-03-14", "high", "10:00", "", "1"]),
             ("M3-2", ["2", "Send invoice", "2027-03-12", "Medium", "09:15", "", "y"]),
             ("M3-3", ["2", "X", "2027-03-14", "Urgent", "", ""]),
             ("M3-4", ["2", "", "2027-03-14", "Low", "", ""]),
             ("M3-5", ["4", "2", "2", "4", "2", "3", "4", "2", "1", "1"]),
             ("M3-6", ["2", "Buy", "2027-03-20", "Low", "", "", "4", "1", "3", "4", "2", "2", "1"]),
             ("M3-7", ["3", "1", "", "", "09:30", "", "", "n"]),
             ("M3-8", ["5", "3", "n", "1", "5", "3", "y", "1"])]
    out = run_session(steps)
    checks = {
        "M3-1": lambda t: "ok Saved" in t and "[To Do] Write report" in t and "(High)" in t,
        "M3-2": lambda t: "Team Sync" in t and "Warning" in t and "ok Saved" in t,
        "M3-3": lambda t: "[priority]" in t,
        "M3-4": lambda t: "[title]" in t,
        "M3-5": lambda t: t.count("Status is now") == 3 and "Status is now In Progress" in t and "Status is now Done" in t
                          and "[To Do] Write report  due 2027-03-14 10:00 (High)" in t,
        "M3-6": lambda t: all(s in t for s in ("[To Do] Buy", "[In Progress] Write report", "[Done] Send invoice")),
        "M3-7": lambda t: "Warning" in t and "Team Sync" in t and "Cancelled" in t,
        "M3-8": lambda t: "Buy" in before(t, "ok Deleted") and "Buy" not in after(t, "ok Deleted") and "ok Deleted" in t,
    }
    evaluate(out, checks, {"M3-1": r"^\[|Saved", "M3-2": r"Warning|Saved", "M3-5": r"Status is now|^\[",
                           "M3-6": r"^\[", "M3-7": r"Warning|Cancelled", "M3-8": r"^\[|Deleted"})
    return out


# ------------------------------------------------------------------ M4 Goals
def m4():
    steps = [("setup", SIGNUP),
             ("M4-1", ["5", "2", "Learn Spanish", "B1 level", "2027-12-31"]),
             ("M4-2", ["2", "Run 10 km", "", "", "1"]),
             ("M4-3", ["3", "1", "", "", "", "65", "1"]),
             ("M4-4", ["3", "1", "", "", "", "100", "1"]),
             ("M4-5", ["3", "1", "", "", "", "120", "3", "1", "", "", "", "-5", "1"]),
             ("M4-6", ["3", "1", "", "", "", "90", "1"]),
             ("M4-7", ["4", "2", "n", "1", "4", "2", "y", "1"])]
    out = run_session(steps)
    checks = {
        "M4-1": lambda t: "Goal created (Active, 0%)" in t,
        "M4-2": lambda t: "Goal created" in t and "Run 10 km: 0% (Active)" in t and "Learn Spanish: 0% (Active)" in t,
        "M4-3": lambda t: "Status: Active" in t and "Learn Spanish: 65% (Active)" in t,
        "M4-4": lambda t: "Status: Completed" in t and "Learn Spanish: 100% (Completed)" in t,
        "M4-5": lambda t: t.count("[progress]") == 2 and "Learn Spanish: 100% (Completed)" in t,
        "M4-6": lambda t: "Status: Active" in t and "Learn Spanish: 90% (Active)" in t,
        "M4-7": lambda t: "Run 10 km" in before(t, "ok Deleted") and "Run 10 km" not in after(t, "ok Deleted") and "ok Deleted" in t,
    }
    evaluate(out, checks, {"M4-1": r"created", "M4-2": r"created|%", "M4-3": r"Saved|%", "M4-4": r"Saved|%",
                           "M4-5": r"\[progress\]|%", "M4-6": r"Saved|%", "M4-7": r"%|Deleted"})
    return out


# ------------------------------------------------------------------ M7 Dashboard
def m7():
    today = date.today()
    d = lambda n: (today + timedelta(days=n)).isoformat()
    steps = [("setup", SIGNUP),
             ("M7-1", ["1", "0"]),
             ("setup2", ["3", "2", "Dentist", d(3), "10:00", "11:00", "", "", "0",
                         "6", "2", "Party", d(20), "18:00", "", "", "", "1", "", "0",
                         "4", "2", "T1", d(2), "High", "", "", "2", "T2", d(1), "Low", "", "", "4", "1", "3", "0",
                         "5", "2", "G1", "", "", "2", "G2", "", "", "3", "1", "", "", "", "40",
                         "3", "2", "", "", "", "100", "0",
                         "7", "2", "500", d(-5), d(25), "Food", "", "5", "300", d(0), "Food", "", "0"]),
             ("M7-2", ["1"]),
             ("M7-3", ["1", "2", "Food"]),
             ("M7-4", ["1", "3", "2027-03-20", "2027-03-01"]),
             ("M7-5", ["2", "1"]),
             ("M7-6", ["3"]),
             ("M7-7", ["0", "0", "1", "Omar Said", "omar@test.com", "Passw0rd1", "2", "omar@test.com",
                       "Passw0rd1", "1"])]
    out = run_session(steps)
    checks = {
        "M7-1": lambda t: all(s in t for s in ("Nothing planned", "No pending tasks", "No active goals", "No active budget")),
        "M7-2": lambda t: all(s in t for s in ("Dentist", "T1", "G1", "TOTAL spent 300.00 | remaining 200.00"))
                          and not any(s in t for s in ("Party", "T2", "G2")),
        "M7-3": lambda t: "Food" in t and "Total: 300.00" in t,
        "M7-4": lambda t: "[date_range]" in t and "Total: 300.00" in t,
        "M7-5": lambda t: "Active goals (0 active, 0 completed)" in t,
        "M7-6": lambda t: "Active goals (1 active, 1 completed)" in t and "Total: 300.00" in t,
        "M7-7": lambda t: "Nothing planned" in t and "Dentist" not in t,
    }
    shows = {"M7-1": r"Nothing|No ", "M7-2": r"Dentist|Party|T1|T2|G1|G2|TOTAL|Total:",
             "M7-3": r"Expense summary|Total:", "M7-4": r"\[date_range\]|Total:",
             "M7-5": r"Active goals", "M7-6": r"Active goals|Total:", "M7-7": r"Nothing|Dentist|Welcome"}
    evaluate(out, checks, shows)
    return out


def main():
    logs = {}
    for name, fn in (("M2", m2), ("M3", m3), ("M4", m4), ("M7", m7)):
        logs[name] = fn()
    log_path = ROOT / "docs" / "manual_run" / "output_log.txt"
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(f"Raw program output per step. Generated {datetime.now():%Y-%m-%d %H:%M}\n")
        for name, out in logs.items():
            for sid, lines in out.items():
                f.write(f"\n===== {name} / {sid} =====\n" + "\n".join(str(l) for l in lines) + "\n")

    md_path = ROOT / "docs" / "MANUAL_TESTING.md"
    rows = md_path.read_text(encoding="utf-8").splitlines()
    notes = {"M7-5": "Goals without a target date are excluded while a period filter is active (target-date rule)."}
    new_rows = []
    for line in rows:
        m = re.match(r"\| (M\d-\d+) \|", line)
        if m and m.group(1) in results:
            cells = line.split("|")
            assert len(cells) == 8, line
            actual, ok = results[m.group(1)]
            cells[4], cells[5] = f" {actual} ", " Pass " if ok else " **Fail** "
            cells[6] = f" {notes.get(m.group(1), '')} "
            line = "|".join(cells)
        new_rows.append(line)
    text = "\n".join(new_rows) + "\n"

    today = f"{date.today():%Y-%m-%d}"
    for mod, name in (("M2", "M2 Appointments"), ("M3", "M3 Tasks"), ("M4", "M4 Goals"), ("M7", "M7 Dashboard")):
        ids = [k for k in results if k.startswith(mod + "-")]
        passed = sum(1 for k in ids if results[k][1])
        text = re.sub(rf"\| {name} \| (\d+) \| \| \| \| \|",
                      lambda mo: f"| {name} | {mo.group(1)} | {passed} | {len(ids) - passed} | scripted run | {today} |", text)
    text = text.replace(
        "Tester: ____________   Date: ____________   Build / commit: ____________",
        "Tester: ____________   Date: ____________   Build / commit: ____________\n\n"
        "**Execution method:** M2, M3, M4 and M7 were executed against the real application by the script "
        "`docs/manual_run/run_manual_checks.py`. It types the inputs of every step into the CLI and records "
        "what the program printed (full log: `docs/manual_run/output_log.txt`). It is a scripted execution "
        "of the manual steps, not a person typing at the keyboard. M1, M5 and M6 are executed by hand.")
    md_path.write_text(text, encoding="utf-8")
    failed = [k for k, v in results.items() if not v[1]]
    print(f"{len(results)} steps run, {len(results) - len(failed)} passed, failed: {failed or 'none'}")


if __name__ == "__main__":
    main()

# season_desk.py
# Program: EarningsWatch Season Desk (terminal tool)
# Executed by: Madeleine
# Section: AIT 512-001

import csv
import datetime
import os
import re

from top_k_full_sort import EarningsRecord
from top_k_quickselect import top_k_quickselect

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(HERE, "data", "defense_eps_events.csv")
REPORT_DIR = os.path.join(HERE, "reports")

CLIENTS = ["BA", "GD", "HII", "LDOS", "LHX", "LMT", "NOC", "RTX", "TXT"]
QUARTER_NAMES = {1: "Q1 (Jan-Mar)", 2: "Q2 (Apr-Jun)", 3: "Q3 (Jul-Sep)", 4: "Q4 (Oct-Dec)"}

MENU_ITEMS = [
    ("1", "Load client list"),
    ("2", "Show Q1 surprises (Jan-Mar)"),
    ("3", "Show Q2 surprises (Apr-Jun)"),
    ("4", "Show Q3 surprises (Jul-Sep)"),
    ("5", "Show Q4 surprises (Oct-Dec)"),
    ("6", "Who surprised us most? (top K results)"),
    ("7", "Who surprised us most? (lowest and highest per client)"),
    ("8", "Save report to file"),
    ("9", "Quit"),
]

# Everything the desk knows after option 1 loads the client list
state = {"all_records": [], "season": [], "season_year": None, "k": 10}

# ANSI colors: teal frame, pink keys and negatives, mint values, grey notes
RESET = "\033[0m"
TEAL = "\033[38;5;79m"
PINK = "\033[38;5;211m"
MINT = "\033[38;5;121m"
GREY = "\033[38;5;245m"
BOLD = "\033[1m"
ANSI_RE = re.compile(r"\033\[[0-9;]*m")
WIDTH = 74
use_color = True

if os.name == "nt":
    os.system("")  # turns on color codes in older Windows consoles

PLANET = [
    '        .-"""""-.',
    "   .---_/ (   ) \\_---.",
    "  (____.-'`-----'`-.____)",
    "        '-._______.-'",
]


def paint(text, color):
    if not use_color:
        return text
    return color + text + RESET


def visible_len(text):
    return len(ANSI_RE.sub("", text))


def pad_to(text, width):
    return text + " " * max(0, width - visible_len(text))


def boxed(lines, title=""):
    inner = WIDTH - 2
    label = " %s " % title if title else ""
    rule = "─" * max(0, inner - 1 - len(label))
    top = paint("┌─", TEAL) + paint(label, PINK + BOLD) + paint(rule + "┐", TEAL)
    body = [paint("│", TEAL) + " " + pad_to(line, inner - 2) + " " + paint("│", TEAL) for line in lines]
    bottom = paint("└" + "─" * inner + "┘", TEAL)
    return [top] + body + [bottom]


def center(text, width=WIDTH - 4):
    return " " * max(0, (width - visible_len(text)) // 2) + text


def info(text, error=False):
    print(paint(text, PINK if error else MINT))


def pct_text(value):
    return paint("%11.1f%%" % value, PINK if value < 0 else MINT)


def yes_no(question):
    # Keep asking until the analyst types Y or N
    while True:
        answer = input(paint(question + " (Y/N): ", PINK)).strip().upper()
        if answer in ("Y", "N"):
            return answer == "Y"
        info("Please type Y or N.", error=True)


def show_opening_screen():
    print("")
    for art in PLANET:
        print(paint(center(art), TEAL))
    print("")
    lines = [
        center(paint("EARNINGSWATCH SEASON DESK", TEAL + BOLD)),
        center(paint("● ", PINK) + paint("● ", TEAL) + paint("●", MINT)),
        "",
        "You are a junior analyst. Your supervisor needs the",
        "Q1 to Q4 surprise numbers for each client before Monday.",
        "Use the menu to pull them, then decide which to look at first.",
    ]
    print("\n".join(boxed(lines, "SCENARIO")))


def show_menu():
    lines = [paint(" %s " % key, PINK + BOLD) + "  " + label for key, label in MENU_ITEMS]
    print("")
    print("\n".join(boxed(lines, "MENU")))


def load_client_list():
    records = []
    with open(DATA_FILE, newline="") as f:
        for row in csv.DictReader(f):
            if row["ticker"] in CLIENTS:
                records.append(EarningsRecord(
                    row["ticker"],
                    row["earnings_date"],
                    float(row["eps_estimate"]),
                    float(row["eps_actual"]),
                ))
    state["all_records"] = records
    # The season is the most recent year with results in all four quarters
    quarters_by_year = {}
    for r in records:
        year = int(r.earnings_date[:4])
        quarters_by_year.setdefault(year, set()).add(quarter_of(r))
    full_years = [y for y, qs in quarters_by_year.items() if qs == {1, 2, 3, 4}]
    state["season_year"] = max(full_years)
    state["season"] = [r for r in records if int(r.earnings_date[:4]) == state["season_year"]]


def quarter_of(record):
    month = int(record.earnings_date[5:7])
    return (month - 1) // 3 + 1


def quarter_view(q):
    rows = sorted((r for r in state["season"] if quarter_of(r) == q), key=lambda r: r.earnings_date)
    title = "%s  |  season %d" % (QUARTER_NAMES[q], state["season_year"])
    lines = [paint("%-8s %-12s %10s %10s %12s" % ("TICKER", "DATE", "EPS EST", "EPS ACT", "SURPRISE %"), TEAL + BOLD)]
    if not rows:
        lines.append(paint("No results in this quarter.", GREY))
    for r in rows:
        lines.append("%s %-12s %10.2f %10.2f %s" % (
            paint("%-8s" % r.ticker, MINT), r.earnings_date, r.eps_estimate, r.eps_actual, pct_text(r.surprise_pct)))
    return title, lines


def top_view(k):
    top = top_k_quickselect(state["season"], k)
    title = "TOP %d SURPRISES  |  season %d" % (k, state["season_year"])
    lines = [paint("%-5s %-8s %-12s %12s" % ("RANK", "TICKER", "DATE", "SURPRISE %"), TEAL + BOLD)]
    for rank, r in enumerate(top, start=1):
        lines.append("%-5d %s %-12s %s" % (rank, paint("%-8s" % r.ticker, MINT), r.earnings_date, pct_text(r.surprise_pct)))
    return title, lines


def extremes_view():
    title = "LOWEST AND HIGHEST PER CLIENT  |  season %d" % state["season_year"]
    lines = [paint("%-8s %12s %12s" % ("TICKER", "LOWEST %", "HIGHEST %"), TEAL + BOLD)]
    for ticker in CLIENTS:
        mine = [r for r in state["season"] if r.ticker == ticker]
        name = paint("%-8s" % ticker, MINT)
        if not mine:
            lines.append("%s %s %s" % (name, paint("%12s" % "none", GREY), paint("%12s" % "none", GREY)))
            continue
        low = min(mine, key=lambda r: r.surprise_pct)
        high = max(mine, key=lambda r: r.surprise_pct)
        lines.append("%s %s %s" % (name, pct_text(low.surprise_pct), pct_text(high.surprise_pct)))
    return title, lines


def show_view(view):
    title, lines = view
    print("")
    print("\n".join(boxed(lines, title)))


def save_report():
    global use_color
    os.makedirs(REPORT_DIR, exist_ok=True)
    stamp = datetime.date.today().isoformat()
    path = os.path.join(REPORT_DIR, "season_report_%d_%s.txt" % (state["season_year"], stamp))
    lines = ["EarningsWatch Season Report", "Analyst: Junior Analyst", "Date: " + stamp, ""]
    use_color = False  # plain text in the file
    try:
        for title, body in (top_view(state["k"]), extremes_view()):
            lines += [title] + body + [""]
    finally:
        use_color = True
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    info("Report saved to: " + path)


def need_list():
    if not state["season"]:
        info("Load the client list first (option 1).", error=True)
        return False
    return True


def main():
    if os.name == "nt":
        os.system("")
    print(paint("Program: EarningsWatch Season Desk", GREY))
    print(paint("Executed by: Madeleine", GREY))
    print(paint("Section: AIT 512-001", GREY))
    print(paint("Date: " + datetime.date.today().isoformat(), GREY))
    show_opening_screen()

    while True:
        show_menu()
        choice = input(paint("Choose 1-9: ", PINK)).strip()

        if choice == "1":
            if yes_no("Load the client list (%d clients)?" % len(CLIENTS)):
                load_client_list()
                info("Loaded %d results. Season %d has %d results." % (
                    len(state["all_records"]), state["season_year"], len(state["season"])))

        elif choice in ("2", "3", "4", "5"):
            if need_list():
                show_view(quarter_view(int(choice) - 1))

        elif choice == "6":
            if need_list():
                if yes_no("Change K from %d?" % state["k"]):
                    new_k = input(paint("Enter a new K (1 to 50): ", PINK)).strip()
                    if new_k.isdigit() and 1 <= int(new_k) <= 50:
                        state["k"] = int(new_k)
                    else:
                        info("K must be a number from 1 to 50. Keeping K = %d." % state["k"], error=True)
                show_view(top_view(state["k"]))

        elif choice == "7":
            if need_list():
                show_view(extremes_view())

        elif choice == "8":
            if need_list() and yes_no("Save the report to a file?"):
                save_report()

        elif choice == "9":
            info("Goodbye.")
            break

        else:
            info("Please choose a number from 1 to 9.", error=True)


if __name__ == "__main__":
    main()

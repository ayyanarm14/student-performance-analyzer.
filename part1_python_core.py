"""part1_python_core.py - Part 1: Python core (menu, collections, strings, comprehensions)."""
import sys


def sample_records():
    """5 sample records as a list of dictionaries (+ tuple and set examples)."""
    return [
        {"Student_ID": "S1001", "Name": "  anita rajan ", "Department": "CS", "Average": 82.4},
        {"Student_ID": "S1002", "Name": "KARTHIK iyer", "Department": "IT", "Average": 71.0},
        {"Student_ID": "S1003", "Name": "meena  nathan", "Department": "ECE", "Average": 64.5},
        {"Student_ID": "S1004", "Name": "Suresh Pillai", "Department": "CS", "Average": 38.2},
        {"Student_ID": "S1005", "Name": "divya murugan", "Department": "Commerce", "Average": 77.9},
    ]


def string_demo(records):
    for r in records:
        name = r["Name"].strip().title()                 # strip + title
        parts = name.split()                             # split
        print(f"{name!r:20} first={parts[0]:8} last={parts[-1]:8} initials={name[0]}{parts[-1][0]}")
        # slicing: first 3 letters of the ID digits
    print("ID digits via slicing:", [r["Student_ID"][1:] for r in records])


def comprehension_demo(records):
    high = [r["Name"].strip().title() for r in records if r["Average"] > 75]      # list comp
    depts = {r["Department"] for r in records}                                     # set comp
    totals = {r["Student_ID"]: round(r["Average"] * 5, 1) for r in records}        # dict comp
    print("Marks > 75:", high)
    print("Unique departments:", sorted(depts))
    print("{ID: total}:", totals)


def tuple_set_demo():
    point = ("S1001", 82.4)                      # tuple: immutable record
    uid, avg = point                             # unpacking
    a, b = {"CS", "IT", "ECE"}, {"IT", "ECE", "Commerce"}
    print("Tuple:", point, "->", uid, avg)
    print("Set union:", sorted(a | b), "| intersection:", sorted(a & b), "| difference:", sorted(a - b))


def find_student(records, sid):
    for r in records:
        if r["Student_ID"].upper() == sid.strip().upper():
            return r
    return None


def toppers(records, n=5):
    return sorted(records, key=lambda r: r["Average"], reverse=True)[:n]


def count_by_department(records):
    counts = {}
    for r in records:
        counts[r["Department"]] = counts.get(r["Department"], 0) + 1
    return counts


def menu(records, inputs=None):
    """Menu-driven program. Pass `inputs` (a list) to run non-interactively."""
    feed = iter(inputs) if inputs is not None else None
    ask = (lambda p: next(feed)) if feed else input
    while True:
        print("\n=== Student Menu ===\n1. Lookup by ID\n2. Toppers\n3. Count by department\n4. Exit")
        try:
            choice = ask("Choose 1-4: ").strip()
        except (StopIteration, EOFError):
            break
        if choice == "1":
            sid = ask("Student ID: ")
            r = find_student(records, sid)
            print(r if r else "No student with that ID.")
        elif choice == "2":
            for i, r in enumerate(toppers(records), 1):
                print(f"{i}. {r['Student_ID']} {' '.join(r['Name'].split()).title()} - {r['Average']}")
        elif choice == "3":
            for d, c in count_by_department(records).items():
                print(f"{d}: {c}")
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice, try again.")
            continue


if __name__ == "__main__":
    recs = sample_records()
    string_demo(recs)
    comprehension_demo(recs)
    tuple_set_demo()
    if "--demo" in sys.argv or not sys.stdin.isatty():
        menu(recs, inputs=["1", "s1003", "2", "3", "9", "4"])
    else:
        menu(recs)

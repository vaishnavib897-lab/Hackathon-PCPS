"""Part C: analytics. Used by main.py and extra.py."""
# Statuses that mean the repair is finished
DONE = ("Completed", "Delivered")
# Smaller number = more urgent (used for sorting)
PRIORITY = {"High": 0, "Medium": 1, "Low": 2}


# Turns "2026-12-22" into a day number, so two dates can be subtracted
def day_number(text):
    parts = text.split("-")                  # ["2026", "12", "22"]
    year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
    month_days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    # Leap year rule: February has 29 days
    if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
        month_days[1] = 29
    # days in all earlier years, including one extra per leap year
    y = year - 1
    total = y * 365 + y // 4 - y // 100 + y // 400
    # add earlier months of this year, then the day
    return total + sum(month_days[:month - 1]) + day


# Number of days from start date to end date
def days(start, end):
    return day_number(end) - day_number(start)


# Counts how many times each item appears: {"battery": 2, "screen": 1}
def count(items):
    result = {}
    for item in items:
        result[item] = result.get(item, 0) + 1
    return result


# Converts {item: count} into a list of (item, count), biggest first
def ranked(counts):
    return sorted(counts.items(), key=lambda pair: pair[1], reverse=True)


# Average of a list; gives 0 for an empty list (avoids dividing by zero)
def average(values):
    if len(values) == 0:
        return 0
    return round(sum(values) / len(values), 2)


# One class holding all the analytics and report functions
class Analytics:
    # Runs when the object is created: keeps each dictionary of records
    def __init__(self, data, today):
        self.today = today                   # "YYYY-MM-DD", for overdue checks
        self.customers = data["customers"]
        self.devices = data["devices"]
        self.technicians = data["technicians"]
        self.parts = data["parts"]
        self.requests = data["requests"]

    # ----- helpers -----
    # Device record that a request belongs to
    def device(self, r):
        return self.devices[r["device_id"]]

    # All finished requests (filter keeps those passing the test)
    def done(self):
        return list(filter(lambda r: r["status"] in DONE, self.requests.values()))

    # Requests that are neither finished nor cancelled
    def pending(self):
        return {s: r for s, r in self.requests.items()
                if r["status"] not in DONE + ("Cancelled",)}

    # Quantity x price for each part, then added up (map + lambda)
    def parts_cost(self, r):
        return sum(map(lambda u: u["cost"], r.get("parts_used", [])))

    # True if the job went past its expected date
    def overdue(self, r):
        if r["status"] == "Cancelled" or not r.get("expected_date"):
            return False
        # finished jobs are compared with completion date, others with today
        end = self.today
        if r["status"] in DONE:
            end = r["completed_date"]
        return days(r["expected_date"], end) > 0

    # Groups finished jobs and averages a value for each group.
    # key and value are functions (lambdas) passed in by the caller
    def group_average(self, key, value):
        groups = {}
        for r in self.done():
            name = key(r)                    # which group this job belongs to
            if name not in groups:
                groups[name] = []
            groups[name].append(value(r))
        result = {}
        for name in groups:
            result[name] = average(groups[name])
        return result

    # Days from reported to completed
    def days_taken(self, r):
        return days(r["reported_date"], r["completed_date"])

    # Technician's name from the ID
    def tech_name(self, tid):
        return self.technicians.get(tid, {}).get("name", "Unassigned")

    # ----- C: analytics -----
    # C1: total, completed, pending, cancelled
    def counts(self):
        return {"Received": len(self.requests), "Completed": len(self.done()),
                "Pending": len(self.pending()),
                "Cancelled": sum(r["status"] == "Cancelled" for r in self.requests.values())}

    # C2: most frequent faults and device types
    def common(self):
        reqs = self.requests.values()
        faults = count([r["fault_description"].strip().lower() for r in reqs])
        types = count([self.device(r)["device_type"] for r in reqs])
        return {"Faults": ranked(faults)[:3],          # [:3] = first three
                "Categories": ranked(types)[:3]}

    # C3: average days from reported to completed, per device type
    def turnaround(self):
        return self.group_average(lambda r: self.device(r)["device_type"],
                                  lambda r: days(r["reported_date"], r["completed_date"]))

    # C4: most completed repairs
    def top_technicians(self):
        c = count([r["technician_id"] for r in self.done()])
        # keep everyone who is tied for the highest count
        return [(self.tech_name(t), n) for t, n in c.items() if n == max(c.values())]

    # C5: money from labour and parts
    def revenue(self):
        labour = sum(r.get("labour_charge", 0) for r in self.done())
        parts = sum(map(self.parts_cost, self.done()))
        return {"Labour": labour, "Spare parts": parts, "Total (before tax)": labour + parts}

    # C6: most used parts
    def consumption(self):
        used = {}                            # part ID -> total quantity
        for r in self.requests.values():
            for u in r.get("parts_used", []):
                pid = u["part_id"]
                used[pid] = used.get(pid, 0) + u["quantity"]
        return [(self.parts.get(p, {}).get("part_name", p), n) for p, n in ranked(used)]

    # C6: parts at or below reorder level
    def low_stock(self):
        return [(p["part_name"], p["quantity"]) for p in self.parts.values()
                if p["quantity"] <= p["reorder_level"]]

    # C7: average cost per device type and brand
    def repair_cost(self):
        return self.group_average(
            lambda r: f'{self.device(r)["device_type"]} / {self.device(r)["brand"]}',
            lambda r: r.get("labour_charge", 0) + self.parts_cost(r))

    # C8: IDs of late requests
    def overdue_list(self):
        return [s for s, r in self.requests.items() if self.overdue(r)]

    # ----- D: reports -----
    # Shows the options and runs the chosen one until you enter 0
    def menu(self):
        options = [
            ("Request counts", self.counts), ("Common faults/categories", self.common),
            ("Avg turnaround (days)", self.turnaround), ("Top technicians", self.top_technicians),
            ("Revenue", self.revenue), ("Low stock", self.low_stock),
            ("Part consumption", self.consumption), ("Avg repair cost", self.repair_cost),
            ("Overdue requests", self.overdue_list)]
        while True:
            print()
            for i, (label, _) in enumerate(options, 1):
                print(f"{i}. {label}")
            choice = input("Choice (0 to exit): ").strip()
            if choice == "0":
                break
            # try/except stops a wrong input from crashing the program
            try:
                number = int(choice)
                if not 1 <= number <= len(options):
                    raise ValueError("no such option")
                label, func = options[number - 1]
                result = func()
                show(label, result)
            except (ValueError, KeyError, TypeError) as error:
                print("Could not run that:", error)
            # pause so the result stays on screen before the menu prints again
            input("\nPress Enter to see the menu again...")


# Prints a result neatly, whether it is a dictionary or a list
def show(title, result):
    print(f"\n--- {title} ---")
    if not result:
        print("No records.")
    elif isinstance(result, dict):
        for key, value in result.items():
            print(f"{key}: {value}")
    else:
        for row in result:
            print(row)

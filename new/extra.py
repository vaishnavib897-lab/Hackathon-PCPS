# Part E: extra member. Same logic as before, now on the real records.

def top_customers(a):
    count = {}
    for r in a.requests.values():
        cid = a.device(r)["customer_id"]
        count[cid] = count.get(cid, 0) + 1
    result = sorted(count.items(), key=lambda x: x[1], reverse=True)
    for cid, total in result[:3]:
        print(a.customers[cid]["name"], "-", total, "requests")

def repeated_repairs(a):
    history = {}
    for sid, r in a.requests.items():
        if r["status"] != "Cancelled":
            history.setdefault(r["device_id"], []).append((sid, r["fault_description"], r["status"]))
    for device, records in history.items():
        if len(records) > 1:
            print("Device", device, records)

def success_rate(a):
    totals = {}                              # technician: [never reopened, finished]
    for r in a.requests.values():
        reopened = "Reopened" in r["history"]
        if r["status"] != "Cancelled" and (reopened or "Completed" in r["history"]):
            t = totals.setdefault(r["technician_id"], [0, 0])
            t[0] += not reopened
            t[1] += 1
    for tech, (good, total) in totals.items():
        print(a.tech_name(tech), "=", round(good / total * 100, 2), "%")

def turnaround(a):
    average = a.group_average(lambda r: r["technician_id"],
                              lambda r: a.days_taken(r))
    if average:
        for tech in average:
            print(a.tech_name(tech), "=", average[tech], "days")
        print("Highest Average:", a.tech_name(max(average, key=average.get)))
        print("Lowest Average:", a.tech_name(min(average, key=average.get)))

def pending_by_priority(a):
    order = {"High": 1, "Medium": 2, "Low": 3}
    pending = sorted(a.pending().items(),
                     key=lambda x: (not a.overdue(x[1]), order[x[1]["priority"]]))
    for sid, r in pending:
        print(sid, r["priority"], "OVERDUE" if a.overdue(r) else "Not Overdue")

def extra_menu(a):
    options = [top_customers, repeated_repairs, success_rate, turnaround, pending_by_priority]
    while True:
        choice = input("\n1.Top customers 2.Repeat repairs 3.Success rate "
                       "4.Turnaround 5.Pending 0.Back: ").strip()
        if choice == "0":
            break
        if choice in ("1", "2", "3", "4", "5"):
            options[int(choice) - 1](a)

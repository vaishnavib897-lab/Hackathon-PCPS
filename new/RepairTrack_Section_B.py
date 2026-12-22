"""
REPAIRTRACK - SECTION B
Service Request, Repair and Billing Management

This section manages:
1. Service request creation
2. Diagnosis and technician assignment
3. Repair status updates
4. Spare-part inventory and usage
5. Estimate approval/rejection
6. Billing and service receipt

Run independently for demonstration. For the full project, connect the lists
customers, devices and technicians to the records created in Section A.
"""

import json
from datetime import date, datetime
from storage import (customers, devices, technicians, spare_parts,
                     service_requests, load_data, save_data)


def find_request(service_id):
    for request in service_requests:
        if request["service_id"].lower() == service_id.lower():
            return request
    return None


def find_part(part_id):
    for part in spare_parts:
        if part["part_id"].lower() == part_id.lower():
            return part
    return None


# B1. CREATE SERVICE REQUEST

def create_service_request():
    print("\n--- CREATE SERVICE REQUEST ---")
    service_id = input("Service ID: ").strip()

    if find_request(service_id):
        print("Service ID already exists.")
        return

    device_id = input("Device ID: ").strip()
    device = next((d for d in devices if d["device_id"] == device_id), None)

    if device is None:
        print("Device is not registered. Register it in Section A first.")
        return

    reported_date = input("Reported date (YYYY-MM-DD): ").strip()
    try:
        datetime.strptime(reported_date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date.")
        return

    fault = input("Fault description: ").strip()
    priority = input("Priority (Low/Medium/High): ").strip().title()

    if priority not in ["Low", "Medium", "High"]:
        print("Invalid priority.")
        return

    request = {
        "service_id": service_id,
        "device_id": device_id,
        "reported_date": reported_date,
        "fault_description": fault,
        "priority": priority,
        "status": "Received",
        "diagnosis": "",
        "estimated_cost": 0.0,
        "technician_id": "",
        "expected_date": "",
        "approval": "Pending",
        "parts_used": [],
        "history": ["Received"],
        "completed_date": "",
        "labour_charge": 0.0,
        "parts_cost": 0.0,
        "tax": 0.0,
        "final_bill": 0.0,
        "bill_created": False
    }

    service_requests.append(request)
    save_data()
    print("Service request created successfully.")


# B2. DIAGNOSIS AND TECHNICIAN ASSIGNMENT

def record_diagnosis():
    service_id = input("Enter Service ID: ").strip()
    request = find_request(service_id)

    if request is None:
        print("Service request not found.")
        return

    request["diagnosis"] = input("Enter diagnosis details: ")
    try:
        request["estimated_cost"] = float(input("Estimated repair cost: Rs. "))
        request["expected_date"] = input("Expected completion date (YYYY-MM-DD): ")
        datetime.strptime(request["expected_date"], "%Y-%m-%d")
    except ValueError:
        print("Invalid cost or date. Please try again.")
        return

    print("\nAvailable technicians:")
    for tech in technicians:
        if tech["availability"].lower() == "available":
            print(tech["technician_id"], tech["name"],
                  "-", tech["specialization"])

    tech_id = input("Enter Technician ID: ").strip()
    technician = next((t for t in technicians
                       if t["technician_id"] == tech_id), None)

    if technician is None:
        print("Technician not found.")
        return

    device = next(d for d in devices if d["device_id"] == request["device_id"])
    if (technician["specialization"].lower() not in
            [device["device_type"].lower(), "all", "general"]):
        print("Technician specialization does not match this device.")
        return

    request["technician_id"] = tech_id
    request["status"] = "Diagnosed"
    request["history"].append("Diagnosed")
    save_data()
    print("Diagnosis recorded and technician assigned.")


# B3. UPDATE REPAIR STATUS

def update_repair_status():
    service_id = input("Enter Service ID: ").strip()
    request = find_request(service_id)

    if request is None:
        print("Service request not found.")
        return

    statuses = ["Received", "Diagnosed", "Awaiting Parts",
                "In Progress", "Completed", "Delivered", "Reopened"]

    print("Available statuses:", statuses)
    new_status = input("Enter new status: ").strip().title()

    if new_status not in statuses:
        print("Invalid status.")
        return

    if new_status == "Completed":
        if not request["diagnosis"] or not request["technician_id"]:
            print("Record diagnosis and assign a technician first.")
            return
        if request["approval"] != "Approved":
            print("Customer approval is required before completion.")
            return

    if new_status == "Delivered" and request["status"] != "Completed":
        print("The repair must be completed before delivery.")
        return

    if request["status"] == "Cancelled":
        print("This request is cancelled.")
        return
    if new_status == "Reopened":
        if request["status"] not in ["Completed", "Delivered"]:
            print("Only finished repairs can be reopened.")
            return
        request["completed_date"] = ""
        request["bill_created"] = False
    if new_status == "Completed":
        request["completed_date"] = date.today().strftime("%Y-%m-%d")
    request["status"] = new_status
    request["history"].append(new_status)
    save_data()
    print("Repair status updated.")


# B4. ADD SPARE PART

def add_spare_part():
    print("\n--- ADD SPARE PART ---")
    part_id = input("Part ID: ").strip()

    if find_part(part_id):
        print("Part ID already exists.")
        return

    try:
        part = {
            "part_id": part_id,
            "part_name": input("Part name: ").strip(),
            "unit_price": float(input("Unit price: Rs. ")),
            "quantity": int(input("Available quantity: ")),
            "reorder_level": int(input("Reorder level: "))
        }
        if min(part["unit_price"], part["quantity"],
               part["reorder_level"]) < 0:
            raise ValueError
    except ValueError:
        print("Enter valid non-negative values.")
        return

    spare_parts.append(part)
    save_data()
    print("Spare part added.")


# B5. RECORD PARTS USED AND REDUCE STOCK

def record_parts_used():
    request = find_request(input("Enter Service ID: ").strip())

    if request is None:
        print("Service request not found.")
        return

    while True:
        part_id = input("Part ID (0 to stop): ").strip()
        if part_id == "0":
            break

        part = find_part(part_id)
        if part is None:
            print("Part not found.")
            continue

        try:
            quantity = int(input("Quantity used: "))
            if quantity <= 0:
                print("Quantity must be positive.")
                continue
        except ValueError:
            print("Enter a valid whole number.")
            continue

        if quantity > part["quantity"]:
            print("Insufficient stock. Available:", part["quantity"])
            continue

        cost = quantity * part["unit_price"]
        part["quantity"] -= quantity

        request["parts_used"].append({
            "part_id": part_id,
            "part_name": part["part_name"],
            "quantity": quantity,
            "unit_price": part["unit_price"],
            "cost": cost
        })

        request["parts_cost"] += cost
        print("Part recorded. Remaining stock:", part["quantity"])

    save_data()


# B6. CUSTOMER APPROVAL OR REJECTION

def customer_approval():
    request = find_request(input("Enter Service ID: ").strip())

    if request is None:
        print("Service request not found.")
        return

    print("Estimated repair cost: Rs.", request["estimated_cost"])
    choice = input("Approve or Reject? (A/R): ").strip().upper()

    if choice == "A":
        request["approval"] = "Approved"
        print("Repair estimate approved.")
    elif choice == "R":
        request["approval"] = "Rejected"
        request["status"] = "Cancelled"
        request["history"].append("Cancelled")
        print("Repair estimate rejected. Request cancelled.")
    else:
        print("Invalid choice.")
        return

    save_data()


# B7. CALCULATE BILL

def generate_bill():
    request = find_request(input("Enter Service ID: ").strip())

    if request is None:
        print("Service request not found.")
        return

    if request["approval"] != "Approved":
        print("Customer approval is required.")
        return

    if request["bill_created"]:
        print("Bill has already been generated.")
        return

    try:
        labour = float(input("Enter labour charges: Rs. "))
        tax_rate = float(input("Enter tax rate (%): "))
        if labour < 0 or tax_rate < 0:
            raise ValueError
    except ValueError:
        print("Enter valid non-negative amounts.")
        return

    parts_cost = sum(part["cost"] for part in request["parts_used"])
    subtotal = labour + parts_cost
    tax = subtotal * tax_rate / 100
    final_amount = subtotal + tax

    request["labour_charge"] = labour
    request["parts_cost"] = parts_cost
    request["tax"] = tax
    request["final_bill"] = final_amount
    request["bill_created"] = True

    save_data()

    print("\n---------- SERVICE BILL ----------")
    print("Service ID       :", request["service_id"])
    print("Labour charges   : Rs.", round(labour, 2))
    print("Spare-part cost  : Rs.", round(parts_cost, 2))
    print("Tax              : Rs.", round(tax, 2))
    print("Final bill       : Rs.", round(final_amount, 2))
    print("----------------------------------")


# B8. GENERATE SERVICE RECEIPT

def generate_receipt():
    request = find_request(input("Enter Service ID: ").strip())

    if request is None:
        print("Service request not found.")
        return

    device = next(d for d in devices
                  if d["device_id"] == request["device_id"])
    customer = next(c for c in customers
                    if c["customer_id"] == device["customer_id"])
    technician = next((t for t in technicians
                       if t["technician_id"] == request["technician_id"]), None)

    print("\n========== REPAIRTRACK RECEIPT ==========")
    print("Service ID :", request["service_id"])
    print("Customer   :", customer["name"])
    print("Device     :", device["brand"], device["model"])
    print("Fault      :", request["fault_description"])
    print("Diagnosis  :", request["diagnosis"])
    print("Technician :", technician["name"] if technician else "Not assigned")
    print("Status     :", request["status"])
    print("Parts used:")
    for part in request["parts_used"]:
        print(part["part_name"], "x", part["quantity"],
              "= Rs.", round(part["cost"], 2))

    if request["bill_created"]:
        print("Labour     : Rs.", round(request["labour_charge"], 2))
        print("Parts cost : Rs.", round(request["parts_cost"], 2))
        print("Tax        : Rs.", round(request["tax"], 2))
        print("TOTAL      : Rs.", round(request["final_bill"], 2))
    else:
        print("Bill not generated.")
    print("=========================================")


# MAIN MENU FOR SECTION B

def section_b_menu():
    load_data()

    while True:
        print("\n========== REPAIRTRACK: SECTION B ==========")
        print("1. Create service request")
        print("2. Record diagnosis and assign technician")
        print("3. Update repair status")
        print("4. Add spare part")
        print("5. Record parts used")
        print("6. Customer approval/rejection")
        print("7. Generate service bill")
        print("8. Generate service receipt")
        print("9. Display all service requests")
        print("0. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            create_service_request()
        elif choice == "2":
            record_diagnosis()
        elif choice == "3":
            update_repair_status()
        elif choice == "4":
            add_spare_part()
        elif choice == "5":
            record_parts_used()
        elif choice == "6":
            customer_approval()
        elif choice == "7":
            generate_bill()
        elif choice == "8":
            generate_receipt()
        elif choice == "9":
            for request in service_requests:
                print(json.dumps(request, indent=4))
        elif choice == "0":
            save_data()
            print("Section B data saved. Exiting.")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    section_b_menu()

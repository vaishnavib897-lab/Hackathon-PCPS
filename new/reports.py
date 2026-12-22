# PART D - REPORTS AND DATA MANAGEMENT
# RepairTrack - main.py

from storage import (customers, devices, technicians, spare_parts,
                     service_requests as services, load_data, save_data)


# parts used and status updates are stored inside each request
def parts_usage():
    return [u for s in services for u in s["parts_used"]]


# 3. CUSTOMER-WISE SERVICE HISTORY

def customer_history():
    customer_id = input("Enter Customer ID: ")
    found = False

    for customer in customers:
        if customer["customer_id"] == customer_id:
            print("\nCustomer Name:", customer["name"])
            print("Phone:", customer["contact"])
            found = True

    if found == False:
        print("Customer not found.")
        return

    print("\nSERVICE HISTORY")
    for device in devices:
        if device["customer_id"] == customer_id:
            print("\nDevice:", device["device_type"])
            print("Device ID:", device["device_id"])
            for service in services:
                if service["device_id"] == device["device_id"]:
                    print("Service ID:", service["service_id"])
                    print("Fault:", service["fault_description"])
                    print("Status:", service["status"])
                    print("Final Bill:", service["final_bill"])


# 4. DEVICE-WISE REPAIR REPORT

def device_report():
    device_id = input("Enter Device ID: ")
    found = False

    for device in devices:
        if device["device_id"] == device_id:
            print("\nDevice Name:", device["device_type"])
            print("Brand:", device["brand"])
            print("Model:", device["model"])
            print("Customer ID:", device["customer_id"])
            found = True

    if found == False:
        print("Device not found.")
        return

    print("\nREPAIR HISTORY")
    for service in services:
        if service["device_id"] == device_id:
            print("\nService ID:", service["service_id"])
            print("Fault:", service["fault_description"])
            print("Status:", service["status"])
            print("Technician ID:", service["technician_id"])
            print("Labour Charge:", service["labour_charge"])
            print("Parts Cost:", service["parts_cost"])
            print("Final Bill:", service["final_bill"])
            print("Status History:", ", ".join(service["history"]))


# 5. TECHNICIAN WORKLOAD REPORT

def technician_workload_report():
    print("\nTECHNICIAN WORKLOAD REPORT")
    for technician in technicians:
        assigned = 0
        completed = 0
        for service in services:
            if service["technician_id"] == technician["technician_id"]:
                if service["status"] != "Cancelled":
                    assigned = assigned + 1
                if service["status"] == "Completed" or service["status"] == "Delivered":
                    completed = completed + 1
        print("\nTechnician:", technician["name"])
        print("Technician ID:", technician["technician_id"])
        print("Assigned Repairs:", assigned)
        print("Completed Repairs:", completed)


# 6. PENDING SERVICE REPORT

def pending_report():
    print("\nPENDING SERVICE REPORT")
    count = 0
    for service in services:
        if (service["status"] != "Completed"
                and service["status"] != "Delivered"
                and service["status"] != "Cancelled"):
            print("\nService ID:", service["service_id"])
            print("Device ID:", service["device_id"])
            print("Fault:", service["fault_description"])
            print("Status:", service["status"])
            count = count + 1
    print("\nTotal Pending Repairs:", count)


# 7. SPARE-PART CONSUMPTION REPORT

def spare_consumption_report():
    print("\nSPARE-PART CONSUMPTION REPORT")
    total_used = 0
    for part in spare_parts:
        quantity_used = 0
        for usage in parts_usage():
            if usage["part_id"] == part["part_id"]:
                quantity_used = quantity_used + int(usage["quantity"])
        print("\nPart Name:", part["part_name"])
        print("Part ID:", part["part_id"])
        print("Quantity Used:", quantity_used)
        total_used = total_used + quantity_used
    print("\nTotal Spare-Part Units Used:", total_used)


# 8. REVENUE REPORT

def revenue_report():
    print("\nREVENUE REPORT")
    labour_revenue = 0
    parts_revenue = 0
    total_revenue = 0

    for service in services:
        if service["status"] == "Completed" or service["status"] == "Delivered":
            labour_revenue = labour_revenue + float(service["labour_charge"])
            parts_revenue = parts_revenue + float(service["parts_cost"])
            total_revenue = total_revenue + float(service["final_bill"])

    print("Labour Revenue:", labour_revenue)
    print("Spare-Part Revenue:", parts_revenue)
    print("Total Revenue:", total_revenue)


# 9. OVERALL SERVICE-CENTRE SUMMARY

def overall_report():
    completed = 0
    pending = 0
    cancelled = 0
    total_revenue = 0
    total_parts_used = 0

    for service in services:
        if service["status"] == "Completed" or service["status"] == "Delivered":
            completed = completed + 1
            total_revenue = total_revenue + float(service["final_bill"])
        elif service["status"] == "Cancelled":
            cancelled = cancelled + 1
        else:
            pending = pending + 1

    for usage in parts_usage():
        total_parts_used = total_parts_used + int(usage["quantity"])

    print("\nOVERALL SERVICE-CENTRE SUMMARY")
    print("Total Customers:", len(customers))
    print("Total Devices:", len(devices))
    print("Total Technicians:", len(technicians))
    print("Total Service Requests:", len(services))
    print("Repairs Completed:", completed)
    print("Pending Repairs:", pending)
    print("Cancelled Requests:", cancelled)
    print("Spare-Part Units Used:", total_parts_used)
    print("Total Revenue:", total_revenue)


# 10. PART D MENU

def reports_menu():
    while True:
        print("\n========== PART D: REPORTS AND DATA MANAGEMENT ==========")
        print("1. Customer-wise Service History")
        print("2. Device-wise Repair Report")
        print("3. Technician Workload Report")
        print("4. Pending Service Report")
        print("5. Spare-Part Consumption Report")
        print("6. Revenue Report")
        print("7. Overall Service-Centre Summary")
        print("8. Save All Records")
        print("9. Load All Records")
        print("0. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            customer_history()
        elif choice == "2":
            device_report()
        elif choice == "3":
            technician_workload_report()
        elif choice == "4":
            pending_report()
        elif choice == "5":
            spare_consumption_report()
        elif choice == "6":
            revenue_report()
        elif choice == "7":
            overall_report()
        elif choice == "8":
            save_data()
            print("All records saved.")
        elif choice == "9":
            load_data()
            print("All records loaded.")
            save_data()
        
        elif choice == "0":
            save_data()
            break
        else:
            print("Invalid choice. Try again.")



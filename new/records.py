# ============================================================
# REPAIRTRACK
# Electronics Repair & Service Management System
# SECTION A: Customer, Device and Technician Management
# ============================================================

# uses the same lists and saving as the other files
from storage import (customers, devices, technicians, service_requests,
                     load_data, save_data)


# -------------------- HELPER FUNCTIONS --------------------

def find_customer(customer_id):
    for customer in customers:
        if customer["customer_id"].lower() == customer_id.lower():
            return customer
    return None


def find_device(device_id):
    for device in devices:
        if device["device_id"].lower() == device_id.lower():
            return device
    return None


def find_technician(technician_id):
    for technician in technicians:
        if technician["technician_id"].lower() == technician_id.lower():
            return technician
    return None


def read_yes_no(prompt):
    while True:
        answer = input(prompt + " (yes/no): ").strip().lower()
        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False
        print("Please enter yes or no.")


# ============================================================
# 1. CUSTOMER MANAGEMENT
# Requirement A1: Register customers
# Requirement A4: Add, display, search, update and delete
# ============================================================

def add_customer():
    print("\n--- REGISTER CUSTOMER ---")

    customer_id = input("Customer ID: ").strip()

    if not customer_id:
        print("Customer ID cannot be empty.")
        return

    if find_customer(customer_id):
        print("Customer ID already exists.")
        return

    customer = {
        "customer_id": customer_id,
        "name": input("Customer Name: ").strip(),
        "contact": input("Contact Number: ").strip(),
        "email": input("Email ID: ").strip(),
        "address": input("Address: ").strip()
    }

    customers.append(customer)
    save_data()
    print("Customer registered successfully!")


def display_customers():
    print("\n--- CUSTOMER RECORDS ---")

    if not customers:
        print("No customer records found.")
        return

    for customer in customers:
        print("-" * 40)
        print("Customer ID:", customer["customer_id"])
        print("Name:", customer["name"])
        print("Contact Number:", customer["contact"])
        print("Email ID:", customer["email"])
        print("Address:", customer["address"])


def search_customer():
    customer_id = input("Enter Customer ID: ").strip()
    customer = find_customer(customer_id)

    if customer:
        print("\nCustomer Found")
        print("Customer ID:", customer["customer_id"])
        print("Name:", customer["name"])
        print("Contact Number:", customer["contact"])
        print("Email ID:", customer["email"])
        print("Address:", customer["address"])
    else:
        print("Customer not found.")


def update_customer():
    customer_id = input("Enter Customer ID to update: ").strip()
    customer = find_customer(customer_id)

    if not customer:
        print("Customer not found.")
        return

    print("Press Enter to keep the current value.")

    fields = [
        ("name", "New Name"),
        ("contact", "New Contact Number"),
        ("email", "New Email ID"),
        ("address", "New Address")
    ]

    for key, label in fields:
        value = input(label + " [" + customer[key] + "]: ").strip()
        if value:
            customer[key] = value

    save_data()
    print("Customer updated successfully!")


def delete_customer():
    customer_id = input("Enter Customer ID to delete: ").strip()
    customer = find_customer(customer_id)

    if not customer:
        print("Customer not found.")
        return

    linked_devices = [
        device for device in devices
        if device["customer_id"].lower() == customer_id.lower()
    ]

    if linked_devices:
        print("Cannot delete this customer because devices are linked to this customer.")
        print("Delete or reassign the customer's devices first.")
        return

    customers.remove(customer)
    save_data()
    print("Customer deleted successfully!")


# ============================================================
# 2. DEVICE MANAGEMENT
# Requirement A2: Maintain device details
# Requirement A4: Add, display, search, update and delete
# Requirement A5: Search by ID, serial number, customer ID, type
# ============================================================

def add_device():
    print("\n--- ADD DEVICE ---")

    if not customers:
        print("Register a customer before adding a device.")
        return

    device_id = input("Device ID: ").strip()

    if not device_id:
        print("Device ID cannot be empty.")
        return

    if find_device(device_id):
        print("Device ID already exists.")
        return

    customer_id = input("Customer ID: ").strip()

    if not find_customer(customer_id):
        print("Customer ID does not exist. Register the customer first.")
        return

    serial_number = input("Serial Number: ").strip()

    for device in devices:
        if device["serial_number"].lower() == serial_number.lower():
            print("This serial number is already registered.")
            return

    device = {
        "device_id": device_id,
        "customer_id": customer_id,
        "device_type": input("Device Type (Mobile/Laptop/Tablet/Appliance): ").strip(),
        "brand": input("Brand: ").strip(),
        "model": input("Model: ").strip(),
        "serial_number": serial_number,
        "purchase_date": input("Purchase Date (DD-MM-YYYY): ").strip()
    }

    devices.append(device)
    save_data()
    print("Device added successfully!")


def display_devices():
    print("\n--- DEVICE RECORDS ---")

    if not devices:
        print("No device records found.")
        return

    for device in devices:
        print("-" * 40)
        print("Device ID:", device["device_id"])
        print("Customer ID:", device["customer_id"])
        print("Device Type:", device["device_type"])
        print("Brand:", device["brand"])
        print("Model:", device["model"])
        print("Serial Number:", device["serial_number"])
        print("Purchase Date:", device["purchase_date"])


def search_device():
    print("\n--- SEARCH DEVICE ---")
    print("1. Search by Device ID")
    print("2. Search by Serial Number")
    print("3. Search by Customer ID")
    print("4. Search by Device Type")

    choice = input("Enter your choice: ").strip()
    results = []

    if choice == "1":
        value = input("Enter Device ID: ").strip().lower()
        results = [
            device for device in devices
            if device["device_id"].lower() == value
        ]

    elif choice == "2":
        value = input("Enter Serial Number: ").strip().lower()
        results = [
            device for device in devices
            if device["serial_number"].lower() == value
        ]

    elif choice == "3":
        value = input("Enter Customer ID: ").strip().lower()
        results = [
            device for device in devices
            if device["customer_id"].lower() == value
        ]

    elif choice == "4":
        value = input("Enter Device Type: ").strip().lower()
        results = [
            device for device in devices
            if device["device_type"].lower() == value
        ]

    else:
        print("Invalid choice.")
        return

    if results:
        print("\n--- SEARCH RESULTS ---")
        for device in results:
            print("-" * 40)
            for key, value in device.items():
                print(key.replace("_", " ").title() + ":", value)
    else:
        print("No matching device found.")


def update_device():
    device_id = input("Enter Device ID to update: ").strip()
    device = find_device(device_id)

    if not device:
        print("Device not found.")
        return

    print("Press Enter to keep the current value.")

    new_customer_id = input(
        "Customer ID [" + device["customer_id"] + "]: "
    ).strip()

    if new_customer_id:
        if not find_customer(new_customer_id):
            print("Customer ID does not exist. Update cancelled.")
            return
        device["customer_id"] = new_customer_id

    fields = [
        ("device_type", "Device Type"),
        ("brand", "Brand"),
        ("model", "Model"),
        ("serial_number", "Serial Number"),
        ("purchase_date", "Purchase Date")
    ]

    for key, label in fields:
        value = input(label + " [" + device[key] + "]: ").strip()

        if value:
            if key == "serial_number":
                duplicate = any(
                    item["serial_number"].lower() == value.lower()
                    and item["device_id"].lower() != device_id.lower()
                    for item in devices
                )
                if duplicate:
                    print("That serial number belongs to another device.")
                    return

            device[key] = value

    save_data()
    print("Device updated successfully!")


def delete_device():
    device_id = input("Enter Device ID to delete: ").strip()
    device = find_device(device_id)

    if not device:
        print("Device not found.")
        return

    if any(r["device_id"] == device["device_id"] for r in service_requests):
        print("Cannot delete: service requests use this device.")
        return

    devices.remove(device)
    save_data()
    print("Device deleted successfully!")


# ============================================================
# 3. TECHNICIAN MANAGEMENT
# Requirement A3: Maintain technician details
# Requirement A4: Add, display, search, update and delete
# ============================================================

def add_technician():
    print("\n--- ADD TECHNICIAN ---")

    technician_id = input("Technician ID: ").strip()

    if not technician_id:
        print("Technician ID cannot be empty.")
        return

    if find_technician(technician_id):
        print("Technician ID already exists.")
        return

    availability = "Available" if read_yes_no("Is the technician available?") else "Not Available"

    technician = {
        "technician_id": technician_id,
        "name": input("Technician Name: ").strip(),
        "specialization": input(
            "Specialization (Mobile/Laptop/Tablet/Appliance): "
        ).strip(),
        "contact": input("Contact Number: ").strip(),
        "availability": availability
    }

    technicians.append(technician)
    save_data()
    print("Technician added successfully!")


def display_technicians():
    print("\n--- TECHNICIAN RECORDS ---")

    if not technicians:
        print("No technician records found.")
        return

    for technician in technicians:
        print("-" * 40)
        print("Technician ID:", technician["technician_id"])
        print("Name:", technician["name"])
        print("Specialization:", technician["specialization"])
        print("Contact Number:", technician["contact"])
        print(
            "Availability:",
            technician["availability"]
        )


def search_technician():
    technician_id = input("Enter Technician ID: ").strip()
    technician = find_technician(technician_id)

    if technician:
        print("\nTechnician Found")
        print("Technician ID:", technician["technician_id"])
        print("Name:", technician["name"])
        print("Specialization:", technician["specialization"])
        print("Contact Number:", technician["contact"])
        print(
            "Availability:",
            technician["availability"]
        )
    else:
        print("Technician not found.")


def update_technician():
    technician_id = input("Enter Technician ID to update: ").strip()
    technician = find_technician(technician_id)

    if not technician:
        print("Technician not found.")
        return

    print("Press Enter to keep the current value.")

    fields = [
        ("name", "New Name"),
        ("specialization", "New Specialization"),
        ("contact", "New Contact Number")
    ]

    for key, label in fields:
        value = input(label + " [" + technician[key] + "]: ").strip()
        if value:
            technician[key] = value

    change_availability = read_yes_no("Do you want to change availability?")
    if change_availability:
        technician["availability"] = "Available" if read_yes_no("Is the technician available?") else "Not Available"

    save_data()
    print("Technician updated successfully!")


def delete_technician():
    technician_id = input("Enter Technician ID to delete: ").strip()
    technician = find_technician(technician_id)

    if not technician:
        print("Technician not found.")
        return

    if any(r["technician_id"] == technician["technician_id"] for r in service_requests):
        print("Cannot delete: service requests use this technician.")
        return

    technicians.remove(technician)
    save_data()
    print("Technician deleted successfully!")


# ============================================================
# 4. ASSIGN TECHNICIAN
# Requirement A6: Assign based on device type and specialization
# ============================================================

def assign_technician():
    print("\n--- ASSIGN TECHNICIAN ---")

    device_id = input("Enter Device ID: ").strip()
    device = find_device(device_id)

    if not device:
        print("Device not found.")
        return

    device_type = device["device_type"].strip().lower()

    matching_technicians = [
        technician for technician in technicians
        if technician["specialization"].strip().lower() == device_type
        and technician["availability"].lower() == "available"
    ]

    if not matching_technicians:
        print("No available technician with matching specialization.")
        return

    print("\nAvailable matching technicians:")
    for technician in matching_technicians:
        print(
            technician["technician_id"],
            "-",
            technician["name"],
            "-",
            technician["specialization"]
        )

    technician_id = input("Enter Technician ID to assign: ").strip()
    selected = find_technician(technician_id)

    if selected not in matching_technicians:
        print("Invalid selection. Choose an available matching technician.")
        return

    # Section A assignment demonstration:
    # mark the selected technician unavailable to avoid double assignment.
    selected["availability"] = "Not Available"

    save_data()
    print(
        selected["name"],
        "has been assigned to device",
        device["device_id"]
    )


# ============================================================
# 5. SUBMENUS
# ============================================================

def customer_menu():
    while True:
        print("\n--- CUSTOMER MANAGEMENT ---")
        print("1. Register Customer")
        print("2. Display Customers")
        print("3. Search Customer")
        print("4. Update Customer")
        print("5. Delete Customer")
        print("6. Back")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_customer()
        elif choice == "2":
            display_customers()
        elif choice == "3":
            search_customer()
        elif choice == "4":
            update_customer()
        elif choice == "5":
            delete_customer()
        elif choice == "6":
            break
        else:
            print("Invalid choice.")


def device_menu():
    while True:
        print("\n--- DEVICE MANAGEMENT ---")
        print("1. Add Device")
        print("2. Display Devices")
        print("3. Search Device")
        print("4. Update Device")
        print("5. Delete Device")
        print("6. Back")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_device()
        elif choice == "2":
            display_devices()
        elif choice == "3":
            search_device()
        elif choice == "4":
            update_device()
        elif choice == "5":
            delete_device()
        elif choice == "6":
            break
        else:
            print("Invalid choice.")


def technician_menu():
    while True:
        print("\n--- TECHNICIAN MANAGEMENT ---")
        print("1. Add Technician")
        print("2. Display Technicians")
        print("3. Search Technician")
        print("4. Update Technician")
        print("5. Delete Technician")
        print("6. Assign Technician to Device")
        print("7. Back")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_technician()
        elif choice == "2":
            display_technicians()
        elif choice == "3":
            search_technician()
        elif choice == "4":
            update_technician()
        elif choice == "5":
            delete_technician()
        elif choice == "6":
            assign_technician()
        elif choice == "7":
            break
        else:
            print("Invalid choice.")


# ============================================================
# MAIN MENU
# ============================================================

def records_menu():
    while True:
        print("\n" + "=" * 52)
        print("                  REPAIRTRACK")
        print("       ELECTRONICS REPAIR & SERVICE SYSTEM")
        print("=" * 52)
        print("1. Customer Management")
        print("2. Device Management")
        print("3. Technician Management")
        print("4. Assign Technician")
        print("5. Display All Records")
        print("6. Back")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            customer_menu()
        elif choice == "2":
            device_menu()
        elif choice == "3":
            technician_menu()
        elif choice == "4":
            assign_technician()
        elif choice == "5":
            display_customers()
            display_devices()
            display_technicians()
        elif choice == "6":
            save_data()
            print("All records saved.")
            break
        else:
            print("Invalid choice. Enter a number from 1 to 6.")


if __name__ == "__main__":
    load_data()
    records_menu()

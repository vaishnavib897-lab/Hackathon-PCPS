# Shared data for every file. All loading and saving happens here.
import csv, json

customers, devices, technicians, spare_parts, service_requests = [], [], [], [], []

# file name, list, column names
TABLES = [
    ("customers.csv", customers, ["customer_id", "name", "contact", "email", "address"]),
    ("devices.csv", devices, ["device_id", "customer_id", "device_type", "brand", "model", "serial_number", "purchase_date"]),
    ("technicians.csv", technicians, ["technician_id", "name", "specialization", "contact", "availability"]),
    ("spare_parts.csv", spare_parts, ["part_id", "part_name", "unit_price", "quantity", "reorder_level"])]

def load_data():
    for filename, records, fields in TABLES:
        records.clear()                      # keep the same list, refill it
        try:
            with open(filename, newline="") as f:
                records.extend(csv.DictReader(f))
        except FileNotFoundError:
            pass
    for part in spare_parts:                 # CSV gives text, so make numbers
        part["unit_price"] = float(part["unit_price"])
        part["quantity"] = int(part["quantity"])
        part["reorder_level"] = int(part["reorder_level"])
    service_requests.clear()
    try:
        with open("service_data.json") as f:
            service_requests.extend(json.load(f)["requests"])
    except FileNotFoundError:
        pass

def save_data():
    for filename, records, fields in TABLES:
        with open(filename, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(records)
    with open("service_data.json", "w") as f:
        json.dump({"requests": service_requests}, f, indent=4)

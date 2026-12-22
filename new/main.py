# Run this file. It connects all the parts.
import storage
from records import records_menu
from RepairTrack_Section_B import section_b_menu
from reports import reports_menu
from analytics import Analytics
from extra import extra_menu

# analytics looks records up by ID, so turn each list into a dictionary
def by_id(records, key):
    return {r[key]: r for r in records}

def make_analytics(today):
    return Analytics({
        "customers": by_id(storage.customers, "customer_id"),
        "devices": by_id(storage.devices, "device_id"),
        "technicians": by_id(storage.technicians, "technician_id"),
        "parts": by_id(storage.spare_parts, "part_id"),
        "requests": by_id(storage.service_requests, "service_id")}, today)

def main():
    storage.load_data()
    today = input("Today (YYYY-MM-DD): ").strip()
    while True:
        print("\n===== REPAIRTRACK =====")
        choice = input("1.Records 2.Service and billing 3.Analytics 4.Reports 5.Insights 0.Exit: ").strip()
        try:
            if choice == "1":
                records_menu()
            elif choice == "2":
                section_b_menu()
            elif choice == "3":
                make_analytics(today).menu()
            elif choice == "4":
                reports_menu()
            elif choice == "5":
                extra_menu(make_analytics(today))
            elif choice == "0":
                storage.save_data()
                break
        except (ValueError, KeyError) as error:
            print("Something went wrong:", error)

if __name__ == "__main__":
    main()

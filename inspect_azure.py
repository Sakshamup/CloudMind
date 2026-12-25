
import gzip
import csv

FILE_PATH = r"datasets\azure2019\cpu_readings_part1.csv.gz"

total_rows = 0
unique_vms = set()

with gzip.open(FILE_PATH, "rt", newline="", encoding="utf-8") as file:

    reader = csv.reader(file)

    for row in reader:

        if len(row) != 5:
            continue

        timestamp = int(row[0])
        vm_id = row[1]

        min_cpu = float(row[2])
        max_cpu = float(row[3])
        avg_cpu = float(row[4])

        total_rows += 1
        unique_vms.add(vm_id)

        if total_rows % 1000000 == 0:
            print(f"Processed {total_rows:,} rows...")

print("\n========== DATASET SUMMARY ==========")
print("Total records:", f"{total_rows:,}")
print("Unique VMs:", f"{len(unique_vms):,}")
print("Average CPU range: 0 to 100")
print("=====================================")

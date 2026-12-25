
import gzip
import csv
import os

INPUT_FILE = r"datasets\azure2019\cpu_readings_part1.csv.gz"
SELECTED_FILE = r"datasets\azure2019\selected_vms.txt"
OUTPUT_FILE = r"datasets\azure2019\azure_cpu_selected.csv"

# Load selected VM identifiers.
with open(SELECTED_FILE, "r") as file:
    selected_vms = set(line.strip() for line in file if line.strip())

print("Selected VMs loaded:", len(selected_vms))

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

total_extracted = 0
vm_counts = {}

# Stream through the compressed source.
with gzip.open(INPUT_FILE, "rt", newline="", encoding="utf-8") as source:

    reader = csv.reader(source)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as output:

        writer = csv.writer(output)

        writer.writerow([
            "timestamp",
            "vm_id",
            "min_cpu",
            "max_cpu",
            "avg_cpu"
        ])

        for row in reader:

            if len(row) != 5:
                continue

            timestamp, vm_id, min_cpu, max_cpu, avg_cpu = row

            if vm_id not in selected_vms:
                continue

            writer.writerow([
                int(timestamp),
                vm_id,
                float(min_cpu),
                float(max_cpu),
                float(avg_cpu)
            ])

            vm_counts[vm_id] = vm_counts.get(vm_id, 0) + 1
            total_extracted += 1

print("\n========== EXTRACTION SUMMARY ==========")
print("Records extracted:", total_extracted)
print("VMs found:", len(vm_counts))
print("Output file:", OUTPUT_FILE)

print("\nMeasurements per selected VM:")
for vm_id, count in list(vm_counts.items())[:10]:
    print(vm_id[:12], count)

print("========================================")

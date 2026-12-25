
import gzip
import csv
from collections import Counter

FILE_PATH = r"datasets\azure2019\cpu_readings_part1.csv.gz"

vm_counts = Counter()

with gzip.open(FILE_PATH, "rt", newline="", encoding="utf-8") as file:

    reader = csv.reader(file)

    for row in reader:

        if len(row) != 5:
            continue

        vm_counts[row[1]] += 1

# Select VMs with the most measurements.
selected_vms = [
    vm_id
    for vm_id, count in vm_counts.most_common(100)
    if count >= 40
]

print("Selected VMs:", len(selected_vms))
print("\nFirst 10 VM IDs:")

for vm_id in selected_vms[:10]:
    print(vm_id)

# Save selected identifiers.
with open("datasets/azure2019/selected_vms.txt", "w") as file:

    for vm_id in selected_vms:
        file.write(vm_id + "\n")

print("\nSaved selected VM identifiers.")

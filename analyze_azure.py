
import gzip
import csv
from collections import Counter

FILE_PATH = r"datasets\azure2019\cpu_readings_part1.csv.gz"

vm_counts = Counter()
total_rows = 0

print("Analyzing VM measurement counts...")

with gzip.open(FILE_PATH, "rt", newline="", encoding="utf-8") as file:

    reader = csv.reader(file)

    for row in reader:

        if len(row) != 5:
            continue

        vm_id = row[1]

        vm_counts[vm_id] += 1
        total_rows += 1

        if total_rows % 1_000_000 == 0:
            print(f"Processed {total_rows:,} records")

counts = sorted(vm_counts.values())

def percentile(values, p):
    index = int((len(values) - 1) * p)
    return values[index]

print("\n========== VM HISTORY ANALYSIS ==========")
print("Total records:", f"{total_rows:,}")
print("Unique VMs:", f"{len(vm_counts):,}")
print("Minimum measurements:", counts[0])
print("Median measurements:", percentile(counts, 0.50))
print("75th percentile:", percentile(counts, 0.75))
print("90th percentile:", percentile(counts, 0.90))
print("95th percentile:", percentile(counts, 0.95))
print("Maximum measurements:", counts[-1])

print("\nVMs with at least:")
print("1 hour of data:", sum(c >= 12 for c in counts))
print("24 hours of data:", sum(c >= 288 for c in counts))
print("7 days of data:", sum(c >= 2016 for c in counts))

print("========================================")

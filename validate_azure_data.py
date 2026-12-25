
import pandas as pd

FILE_PATH = r"datasets\azure2019\azure_cpu_selected.csv"

df = pd.read_csv(FILE_PATH)

print("========== DATASET VALIDATION ==========")

print("\nTotal records:", len(df))
print("Unique VMs:", df["vm_id"].nunique())

# Sort measurements chronologically per VM.
df = df.sort_values(["vm_id", "timestamp"])

# Calculate time differences.
df["time_difference"] = (
    df.groupby("vm_id")["timestamp"].diff()
)

print("\nTimestamp intervals (seconds):")
print(df["time_difference"].value_counts().head(10))

print("\nAverage interval:")
print(df["time_difference"].mean(), "seconds")

print("\nMissing CPU values:")
print(df[["min_cpu", "max_cpu", "avg_cpu"]].isnull().sum())

print("\nCPU statistics:")
print(df[["min_cpu", "max_cpu", "avg_cpu"]].describe())

print("\n========================================")

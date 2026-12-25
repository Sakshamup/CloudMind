
import pandas as pd

FILE_PATH = r"datasets\azure2019\azure_cpu_selected.csv"

df = pd.read_csv(FILE_PATH)
df = df.sort_values(["vm_id", "timestamp"])

# VM IDs with the largest errors
worst_vm_ids = [
    "rYdTBu9KF5OzcKngM2ginb0Hxn+Cis8dCmkmvT1lo4cfkgIXIyDCB5kOtFW5yjDz",
    "cYugYImjey8hwJ3CMNfYAX/NyrxLfJlv3LE6apUpZEiknuAAL5VIXxIP92zqHSnJ",
    "Vk6Ir3hBspHY/ypz/UGauDFZ2jdm88wT5e8AkhsWFpxNFkV/FORfW7XC+sp8hhHd",
    "mVa4KZ6O//zqNBfiJQ9/vStlPW4dQSPjiKwlrHSJYMpy92/7ENCqPyus3SMYUYZJ",
    "UXoXban2eQ7DpsWpkq0I/H21xRP6SqwlfGH/DxerBO1erClo97e+rhhnZP+dtKJ9"
]

for vm_id in worst_vm_ids:

    vm_data = df[df["vm_id"] == vm_id].copy()

    if vm_data.empty:
        print("VM not found:", vm_id)
        continue

    print("\n====================================")
    print("VM:", vm_id)
    print("====================================")

    vm_data["cpu_change"] = vm_data["avg_cpu"].diff()

    print(
        vm_data[
            ["timestamp", "min_cpu", "avg_cpu", "max_cpu", "cpu_change"]
        ].to_string(index=False)
    )

    print("\nCPU statistics:")
    print(vm_data["avg_cpu"].describe())

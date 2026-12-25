
import random


VM_CONFIGURATIONS = [
    {"cpu_cores": 2, "memory_gb": 4},
    {"cpu_cores": 2, "memory_gb": 8},
    {"cpu_cores": 4, "memory_gb": 8},
    {"cpu_cores": 4, "memory_gb": 16},
    {"cpu_cores": 8, "memory_gb": 16},
    {"cpu_cores": 8, "memory_gb": 32},
    {"cpu_cores": 2, "memory_gb": 4},
    {"cpu_cores": 4, "memory_gb": 8},
    {"cpu_cores": 8, "memory_gb": 16},
    {"cpu_cores": 2, "memory_gb": 8},
]


WORKLOAD_PROFILES = [
    {"name": "Light", "cpu": 12, "ram": 22, "variation": 4, "spike": 0.01},
    {"name": "Normal", "cpu": 42, "ram": 48, "variation": 8, "spike": 0.02},
    {"name": "Heavy", "cpu": 76, "ram": 72, "variation": 7, "spike": 0.03},
    {"name": "Bursty", "cpu": 38, "ram": 42, "variation": 10, "spike": 0.12},
    {"name": "Memory Intensive", "cpu": 35, "ram": 78, "variation": 6, "spike": 0.02},
    {"name": "CPU Intensive", "cpu": 82, "ram": 38, "variation": 6, "spike": 0.03},
    {"name": "Mostly Idle", "cpu": 8, "ram": 15, "variation": 3, "spike": 0.01},
    {"name": "Database", "cpu": 55, "ram": 68, "variation": 7, "spike": 0.03},
    {"name": "Web Server", "cpu": 48, "ram": 45, "variation": 9, "spike": 0.05},
    {"name": "Variable", "cpu": 45, "ram": 50, "variation": 15, "spike": 0.08},
]


CURRENT_LOAD = {}

for i, profile in enumerate(WORKLOAD_PROFILES, start=1):
    CURRENT_LOAD[f"VM-{i:03}"] = {
        "cpu": float(profile["cpu"]),
        "ram": float(profile["ram"])
    }


def generate_virtual_machines():

    virtual_machines = []

    for i in range(1, 11):

        vm_id = f"VM-{i:03}"
        profile = WORKLOAD_PROFILES[i - 1]
        current = CURRENT_LOAD[vm_id]

        variation = profile["variation"]

        cpu_change = random.uniform(-variation, variation)
        ram_change = random.uniform(-variation, variation)

        current["cpu"] += cpu_change * 0.25
        current["ram"] += ram_change * 0.25

        current["cpu"] += (
            profile["cpu"] - current["cpu"]
        ) * 0.15

        current["ram"] += (
            profile["ram"] - current["ram"]
        ) * 0.15

        if random.random() < profile["spike"]:
            current["cpu"] += random.uniform(10, 25)
            current["ram"] += random.uniform(5, 20)

        cpu = round(max(1, min(100, current["cpu"])), 2)
        ram = round(max(1, min(100, current["ram"])), 2)

        current["cpu"] = cpu
        current["ram"] = ram

        # Simulate CPU variation during this monitoring interval.
        cpu_min = round(
            max(0, min(100, cpu - random.uniform(0, variation))),
            2
        )

        cpu_max = round(
            max(cpu, min(100, cpu + random.uniform(0, variation))),
            2
        )

        disk = round(random.uniform(25, 75), 2)
        network = round(random.uniform(10, 250), 2)

        if cpu >= 85 or ram >= 85:
            status = "High Usage"
        elif cpu < 20 and ram < 30:
            status = "Underutilized"
        else:
            status = "Healthy"

        configuration = VM_CONFIGURATIONS[i - 1]

        machine = {
            "id": vm_id,
            "name": f"Cloud Server {i}",
            "provider": "CloudMind Simulator",
            "workload_profile": profile["name"],
            "cpu_cores": configuration["cpu_cores"],
            "memory_gb": configuration["memory_gb"],
            "cpu_utilization": cpu,
            "min_cpu": cpu_min,
            "max_cpu": cpu_max,
            "ram_utilization": ram,
            "disk_utilization": disk,
            "network_mbps": network,
            "status": status
        }

        virtual_machines.append(machine)

    return virtual_machines

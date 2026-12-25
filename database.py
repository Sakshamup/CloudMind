
from supabase_client import get_supabase


# ==========================================
# DATA SOURCE IDENTIFIERS
# ==========================================

CURRENT_SIMULATOR_SOURCE = "profile_simulator_v2"

AWS_LOCALSTACK_SOURCE = "aws_localstack"


# ==========================================
# SAVE SIMULATED VM METRICS
# ==========================================

def save_resource_metrics(resources):

    supabase = get_supabase()

    snapshot_response = (
        supabase.table("metric_snapshots")
        .insert({
            "source": CURRENT_SIMULATOR_SOURCE
        })
        .execute()
    )

    snapshot_id = snapshot_response.data[0]["id"]

    records = []

    for vm in resources:

        records.append({
            "snapshot_id": snapshot_id,
            "vm_id": vm["id"],
            "vm_name": vm["name"],
            "cpu_cores": vm["cpu_cores"],
            "memory_gb": vm["memory_gb"],
            "cpu_utilization": vm["cpu_utilization"],
            "min_cpu": vm["min_cpu"],
            "max_cpu": vm["max_cpu"],
            "ram_utilization": vm["ram_utilization"],
            "disk_utilization": vm["disk_utilization"],
            "network_mbps": vm["network_mbps"],
            "status": vm["status"]
        })

    supabase.table("resource_metrics").insert(records).execute()

    return {
        "snapshot_id": snapshot_id,
        "resources_saved": len(records),
        "source": CURRENT_SIMULATOR_SOURCE
    }


# ==========================================
# SAVE AWS LOCALSTACK METRICS
# ==========================================

def save_aws_resource_metrics(resources):

    supabase = get_supabase()

    # Create a separate AWS monitoring snapshot.

    snapshot_response = (
        supabase.table("metric_snapshots")
        .insert({
            "source": AWS_LOCALSTACK_SOURCE
        })
        .execute()
    )

    snapshot_id = snapshot_response.data[0]["id"]

    records = []

    for vm in resources:

        # Save resources when at least one metric is available.

        cpu = vm.get("cpu_utilization")
        ram = vm.get("ram_utilization")
        disk = vm.get("disk_utilization")

        if cpu is None and ram is None and disk is None:
            continue

        records.append({
            "snapshot_id": snapshot_id,
            "vm_id": vm["id"],
            "vm_name": vm["name"],
            "cpu_cores": vm["cpu_cores"],
            "memory_gb": vm["memory_gb"],
            "cpu_utilization": cpu,
            "min_cpu": None,
            "max_cpu": None,
            "ram_utilization": ram,
            "disk_utilization": disk,
            "network_mbps": vm.get("network_mbps"),
            "status": vm["status"]
        })

    if records:

        supabase.table("resource_metrics").insert(
            records
        ).execute()

    return {
        "snapshot_id": snapshot_id,
        "resources_saved": len(records),
        "resources_skipped": len(resources) - len(records),
        "source": AWS_LOCALSTACK_SOURCE
    }


# ==========================================
# GET HISTORICAL METRICS
# ==========================================

def get_historical_metrics(
    limit=100,
    source=CURRENT_SIMULATOR_SOURCE
):

    supabase = get_supabase()

    query = (
        supabase.table("resource_metrics")
        .select(
            "*, metric_snapshots!inner(recorded_at, source)"
        )
        .order("snapshot_id", desc=True)
    )

    if source:
        query = query.eq("metric_snapshots.source", source)

    response = query.limit(limit).execute()

    return response.data


# ==========================================
# GET AWS HISTORICAL METRICS
# ==========================================

def get_aws_historical_metrics(limit=1000):

    return get_historical_metrics(
        limit=limit,
        source=AWS_LOCALSTACK_SOURCE
    )


# ==========================================
# GET VM CPU HISTORY
# ==========================================

def get_vm_cpu_history(
    vm_id,
    limit=10,
    source=CURRENT_SIMULATOR_SOURCE
):

    supabase = get_supabase()

    response = (
        supabase.table("resource_metrics")
        .select(
            "cpu_utilization, min_cpu, max_cpu, "
            "metric_snapshots!inner(recorded_at, source)"
        )
        .eq("vm_id", vm_id)
        .eq("metric_snapshots.source", source)
        .order("snapshot_id", desc=True)
        .limit(limit)
        .execute()
    )

    records = response.data

    # Convert newest-first results into chronological order.

    records.reverse()

    return records

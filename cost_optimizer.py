
# CloudMind - Historical Cost Optimization Engine

from datetime import datetime, timezone


INSTANCE_PRICING = {
    "2_vCPU_4GB": 30.00,
    "2_vCPU_8GB": 45.00,
    "4_vCPU_8GB": 60.00,
    "4_vCPU_16GB": 90.00,
    "8_vCPU_16GB": 120.00,
    "8_vCPU_32GB": 180.00,
}

MAX_MEASUREMENTS_PER_VM = 20

MIN_HOURS_FOR_PRELIMINARY = 24
MIN_HOURS_FOR_REVIEW = 24 * 7


def estimate_monthly_cost(vm):

    instance_key = (
        f"{vm['cpu_cores']}_vCPU_{vm['memory_gb']}GB"
    )

    return INSTANCE_PRICING.get(instance_key, 50.00)


def get_data_confidence(records):

    timestamps = []

    for record in records:

        snapshot = record.get("metric_snapshots", {})

        recorded_at = snapshot.get("recorded_at")

        if recorded_at:

            try:
                timestamp = datetime.fromisoformat(
                    recorded_at.replace("Z", "+00:00")
                )

                if timestamp.tzinfo is None:
                    timestamp = timestamp.replace(
                        tzinfo=timezone.utc
                    )

                timestamps.append(timestamp)

            except (ValueError, TypeError):
                continue

    if len(timestamps) < 3:

        return {
            "monitoring_duration_hours": 0,
            "confidence": "Insufficient data",
            "eligible_for_review": False
        }

    monitoring_duration = (
        max(timestamps) - min(timestamps)
    ).total_seconds() / 3600

    monitoring_duration = round(
        monitoring_duration, 2
    )

    if monitoring_duration >= MIN_HOURS_FOR_REVIEW:

        confidence = "Eligible for review"
        eligible = True

    elif monitoring_duration >= MIN_HOURS_FOR_PRELIMINARY:

        confidence = "Preliminary"
        eligible = False

    else:

        confidence = "Insufficient data"
        eligible = False

    return {
        "monitoring_duration_hours": monitoring_duration,
        "confidence": confidence,
        "eligible_for_review": eligible
    }


def analyze_historical_cost_optimization(history):

    grouped_vms = {}

    for record in history:

        vm_id = record["vm_id"]

        if vm_id not in grouped_vms:
            grouped_vms[vm_id] = []

        grouped_vms[vm_id].append(record)

    results = []

    total_monthly_cost = 0
    potential_monthly_savings = 0
    analyzed_vms = 0

    for vm_id, all_records in grouped_vms.items():

        # Sort the COMPLETE history, newest first.
        all_records.sort(
            key=lambda record: record["snapshot_id"],
            reverse=True
        )

        # Calculate confidence using the COMPLETE history.
        confidence = get_data_confidence(all_records)

        # Use only the latest 20 measurements for utilization.
        records = all_records[:MAX_MEASUREMENTS_PER_VM]

        if len(records) < 3:
            continue

        cpu_values = [
            float(record["cpu_utilization"])
            for record in records
        ]

        ram_values = [
            float(record["ram_utilization"])
            for record in records
        ]

        average_cpu = sum(cpu_values) / len(cpu_values)
        average_ram = sum(ram_values) / len(ram_values)

        peak_cpu = max(cpu_values)
        peak_ram = max(ram_values)

        latest_record = records[0]

        vm = {
            "cpu_cores": latest_record["cpu_cores"],
            "memory_gb": latest_record["memory_gb"]
        }

        current_cost = estimate_monthly_cost(vm)

        total_monthly_cost += current_cost
        analyzed_vms += 1

        recommendation = None
        estimated_savings = 0
        opportunity = "No change required"

        if (
            average_cpu < 20
            and average_ram < 30
            and peak_cpu < 70
            and peak_ram < 75
        ):

            opportunity = "Strong downsizing candidate"

            recommendation = (
                "Consistently low resource usage. "
                "Review this VM for downsizing."
            )

            estimated_savings = current_cost * 0.30

        elif (
            average_cpu < 35
            and average_ram < 40
            and peak_cpu < 85
            and peak_ram < 85
        ):

            opportunity = "Possible downsizing candidate"

            recommendation = (
                "Moderate resource usage. "
                "Review whether a smaller VM can handle peak demand."
            )

            estimated_savings = current_cost * 0.15

        elif average_cpu >= 85 or average_ram >= 85:

            opportunity = "Capacity review required"

            recommendation = (
                "Historical average utilization is high. "
                "Review capacity and consider scaling up."
            )

        elif peak_cpu >= 85 or peak_ram >= 85:

            opportunity = "Peak usage warning"

            recommendation = (
                "Occasional high utilization detected. "
                "Investigate workload spikes before resizing."
            )

        if recommendation:

            if not confidence["eligible_for_review"]:

                estimated_savings = 0

                recommendation += (
                    " Historical monitoring duration is insufficient "
                    "for a reliable resizing decision."
                )

            potential_monthly_savings += estimated_savings

            results.append({

                "vm_id": vm_id,
                "vm_name": latest_record["vm_name"],

                "average_cpu_utilization": round(average_cpu, 2),
                "average_ram_utilization": round(average_ram, 2),

                "peak_cpu_utilization": round(peak_cpu, 2),
                "peak_ram_utilization": round(peak_ram, 2),

                "measurements_analyzed": len(records),

                "current_monthly_cost_usd": round(
                    current_cost, 2
                ),

                "estimated_monthly_savings_usd": round(
                    estimated_savings, 2
                ),

                "opportunity": opportunity,

                "monitoring_duration_hours": confidence[
                    "monitoring_duration_hours"
                ],

                "confidence": confidence["confidence"],

                "eligible_for_review": confidence[
                    "eligible_for_review"
                ],

                "recommendation": recommendation

            })

    return {

        "currency": "USD",

        "data_source": "Supabase historical metrics",

        "total_vms_analyzed": analyzed_vms,

        "total_monthly_cost_usd": round(
            total_monthly_cost, 2
        ),

        "potential_monthly_savings_usd": round(
            potential_monthly_savings, 2
        ),

        "potential_annual_savings_usd": round(
            potential_monthly_savings * 12, 2
        ),

        "resources_with_cost_insights": len(results),

        "recommendations": results

    }

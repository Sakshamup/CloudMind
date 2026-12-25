
from datetime import datetime, timezone


def analyze_resources(resources):

    recommendations = []

    for vm in resources:

        cpu = vm["cpu_utilization"]
        ram = vm["ram_utilization"]

        recommendation = None

        if cpu >= 85 or ram >= 85:

            recommendation = {
                "vm_id": vm["id"],
                "vm_name": vm["name"],
                "severity": "Critical",
                "issue": "High Resource Utilization",
                "recommendation": "Consider scaling up the virtual machine",
                "reason": (
                    f"CPU utilization is {cpu}% "
                    f"and RAM utilization is {ram}%."
                ),
                "action": (
                    "Increase CPU or RAM capacity after checking "
                    "workload requirements."
                )
            }

        elif cpu < 20 and ram < 30:

            recommendation = {
                "vm_id": vm["id"],
                "vm_name": vm["name"],
                "severity": "Medium",
                "issue": "Underutilized Resources",
                "recommendation": "Consider downsizing the virtual machine",
                "reason": (
                    f"CPU utilization is {cpu}% "
                    f"and RAM utilization is {ram}%."
                ),
                "action": (
                    "Evaluate a smaller instance type to reduce resource waste."
                )
            }

        elif cpu >= 75:

            recommendation = {
                "vm_id": vm["id"],
                "vm_name": vm["name"],
                "severity": "High",
                "issue": "High CPU Utilization",
                "recommendation": "Investigate CPU bottlenecks",
                "reason": (
                    f"CPU utilization is {cpu}% "
                    f"while RAM utilization is {ram}%."
                ),
                "action": (
                    "Inspect workload patterns and consider adding CPU capacity."
                )
            }

        elif ram >= 75:

            recommendation = {
                "vm_id": vm["id"],
                "vm_name": vm["name"],
                "severity": "High",
                "issue": "High Memory Utilization",
                "recommendation": "Investigate memory pressure",
                "reason": (
                    f"RAM utilization is {ram}% "
                    f"while CPU utilization is {cpu}%."
                ),
                "action": (
                    "Inspect memory consumption and consider increasing RAM."
                )
            }

        if recommendation:
            recommendations.append(recommendation)

    return {
        "total_resources_analyzed": len(resources),
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }


# Convert database timestamps into timezone-aware datetime objects.

def parse_timestamp(timestamp):

    if not timestamp:
        return None

    try:
        parsed = datetime.fromisoformat(
            timestamp.replace("Z", "+00:00")
        )

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)

        return parsed

    except (ValueError, TypeError, AttributeError):
        return None


# Historical resource optimization

def analyze_historical_resources(history):

    vm_groups = {}

    for record in history:

        vm_id = record["vm_id"]

        if vm_id not in vm_groups:
            vm_groups[vm_id] = []

        vm_groups[vm_id].append(record)

    recommendations = []
    insufficient_data_vms = 0

    for vm_id, records in vm_groups.items():

        # Sort records chronologically.

        records.sort(
            key=lambda record: record.get("snapshot_id", 0)
        )

        measurement_count = len(records)

        if measurement_count < 3:
            insufficient_data_vms += 1
            continue

        cpu_values = [
            float(record["cpu_utilization"])
            for record in records
        ]

        ram_values = [
            float(record["ram_utilization"])
            for record in records
        ]

        average_cpu = sum(cpu_values) / measurement_count
        average_ram = sum(ram_values) / measurement_count

        peak_cpu = max(cpu_values)
        peak_ram = max(ram_values)

        timestamps = []

        for record in records:

            snapshot = record.get("metric_snapshots", {})

            if isinstance(snapshot, list):
                snapshot = snapshot[0] if snapshot else {}

            timestamp = parse_timestamp(
                snapshot.get("recorded_at")
            )

            if timestamp:
                timestamps.append(timestamp)

        if len(timestamps) >= 2:

            monitoring_duration = (
                max(timestamps) - min(timestamps)
            ).total_seconds() / 3600

        else:
            monitoring_duration = 0

        # Determine evidence confidence.

        if monitoring_duration >= 168:

            confidence = "High"
            confidence_reason = "At least 7 days of monitoring data."

        elif monitoring_duration >= 24:

            confidence = "Preliminary"
            confidence_reason = "At least 24 hours of monitoring data."

        else:

            confidence = "Insufficient"
            confidence_reason = "Less than 24 hours of monitoring data."

        vm_name = records[-1]["vm_name"]

        recommendation = None

        evidence = {
            "average_cpu": round(average_cpu, 1),
            "average_ram": round(average_ram, 1),
            "peak_cpu": round(peak_cpu, 1),
            "peak_ram": round(peak_ram, 1),
            "monitoring_hours": round(monitoring_duration, 1),
            "measurements_analyzed": measurement_count
        }

        # Sustained overload.

        if average_cpu >= 85 or average_ram >= 85:

            recommendation = {
                "severity": "Critical",
                "issue": "Sustained Resource Overload",
                "recommendation": "Review additional CPU or RAM capacity",
                "reason": (
                    f"Average CPU: {average_cpu:.1f}%, "
                    f"average RAM: {average_ram:.1f}%. "
                    f"Peak CPU: {peak_cpu:.1f}%, "
                    f"peak RAM: {peak_ram:.1f}%."
                ),
                "action": (
                    "Review workload requirements and evaluate "
                    "additional capacity."
                ),
                "risk": "High"
            }

        # Recurring high utilization.

        elif average_cpu >= 75 or average_ram >= 75:

            recommendation = {
                "severity": "High",
                "issue": "Consistently High Resource Utilization",
                "recommendation": "Investigate recurring resource pressure",
                "reason": (
                    f"Average CPU: {average_cpu:.1f}%, "
                    f"average RAM: {average_ram:.1f}%. "
                    f"Peak CPU: {peak_cpu:.1f}%, "
                    f"peak RAM: {peak_ram:.1f}%."
                ),
                "action": (
                    "Investigate workload bottlenecks and evaluate "
                    "whether additional capacity is required."
                ),
                "risk": "Elevated"
            }

        # Potential underutilization.

        elif average_cpu < 20 and average_ram < 30:

            if peak_cpu < 70 and peak_ram < 75:

                recommendation = {
                    "severity": "Medium",
                    "issue": "Sustained Resource Underutilization",
                    "recommendation": "Evaluate downsizing this virtual machine",
                    "reason": (
                        f"Average CPU: {average_cpu:.1f}%, "
                        f"average RAM: {average_ram:.1f}%. "
                        f"Peak CPU: {peak_cpu:.1f}%, "
                        f"peak RAM: {peak_ram:.1f}%."
                    ),
                    "action": (
                        "Evaluate a smaller instance configuration while "
                        "checking workload and performance requirements."
                    ),
                    "risk": "Low based on observed utilization"
                }

            else:

                recommendation = {
                    "severity": "Medium",
                    "issue": "Underutilization With Usage Spikes",
                    "recommendation": "Review peak usage before downsizing",
                    "reason": (
                        f"Average CPU: {average_cpu:.1f}%, "
                        f"average RAM: {average_ram:.1f}%, but peak CPU "
                        f"is {peak_cpu:.1f}% and peak RAM is "
                        f"{peak_ram:.1f}%."
                    ),
                    "action": (
                        "Investigate usage spikes before considering "
                        "a smaller instance."
                    ),
                    "risk": "Elevated"
                }

        if recommendation:

            recommendation.update({
                "vm_id": vm_id,
                "vm_name": vm_name,
                "confidence": confidence,
                "confidence_reason": confidence_reason,
                "measurements_analyzed": measurement_count,
                "evidence": evidence
            })

            # Insufficient history must not produce a confident action.

            if confidence == "Insufficient":

                recommendation["action"] = (
                    "Continue collecting monitoring data before "
                    "making infrastructure changes."
                )

            recommendations.append(recommendation)

    return {
        "total_vms_analyzed": len(vm_groups),
        "total_recommendations": len(recommendations),
        "insufficient_data_vms": insufficient_data_vms,
        "recommendations": recommendations
    }

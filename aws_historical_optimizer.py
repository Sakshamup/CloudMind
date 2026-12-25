
from datetime import datetime, timezone


# ==========================================
# CONFIGURATION
# ==========================================

MINIMUM_MEASUREMENTS = 3

HIGH_CPU_AVERAGE = 85
MEDIUM_CPU_AVERAGE = 75

HIGH_RAM_AVERAGE = 90
HIGH_RAM_PEAK = 95

HIGH_DISK_AVERAGE = 90
HIGH_DISK_PEAK = 95


# ==========================================
# TIMESTAMP PARSER
# ==========================================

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


# ==========================================
# METRIC STATISTICS
# ==========================================

def calculate_metric_statistics(records, metric_name):

    values = []

    for record in records:

        value = record.get(metric_name)

        if value is None:
            continue

        try:
            values.append(float(value))
        except (ValueError, TypeError):
            continue

    if not values:
        return None

    return {
        "average": round(sum(values) / len(values), 1),
        "peak": round(max(values), 1),
        "minimum": round(min(values), 1),
        "measurements": len(values)
    }


# ==========================================
# HISTORICAL AWS RESOURCE ANALYSIS
# ==========================================

def analyze_aws_historical_resources(history):

    vm_groups = {}

    # Group AWS measurements by EC2 instance ID.

    for record in history:

        vm_id = record.get("vm_id")

        if not vm_id:
            continue

        if vm_id not in vm_groups:
            vm_groups[vm_id] = []

        vm_groups[vm_id].append(record)

    recommendations = []
    insufficient_data_vms = 0

    for vm_id, records in vm_groups.items():

        records.sort(
            key=lambda record: record.get("snapshot_id", 0)
        )

        # Calculate statistics independently.
        # Older records may not contain RAM or disk data.

        cpu_stats = calculate_metric_statistics(
            records, "cpu_utilization"
        )

        ram_stats = calculate_metric_statistics(
            records, "ram_utilization"
        )

        disk_stats = calculate_metric_statistics(
            records, "disk_utilization"
        )

        # Require sufficient CPU observations for analysis.

        if (
            cpu_stats is None
            or cpu_stats["measurements"] < MINIMUM_MEASUREMENTS
        ):

            insufficient_data_vms += 1
            continue

        average_cpu = cpu_stats["average"]
        peak_cpu = cpu_stats["peak"]

        average_ram = (
            ram_stats["average"] if ram_stats else None
        )

        peak_ram = (
            ram_stats["peak"] if ram_stats else None
        )

        average_disk = (
            disk_stats["average"] if disk_stats else None
        )

        peak_disk = (
            disk_stats["peak"] if disk_stats else None
        )

        # ==========================================
        # MONITORING DURATION
        # ==========================================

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

        # ==========================================
        # CONFIDENCE LEVEL
        # ==========================================

        if monitoring_duration >= 168:

            confidence = "High"
            confidence_reason = (
                "At least 7 days of monitoring data."
            )

        elif monitoring_duration >= 24:

            confidence = "Preliminary"
            confidence_reason = (
                "At least 24 hours of monitoring data."
            )

        else:

            confidence = "Insufficient"
            confidence_reason = (
                "Less than 24 hours of monitoring data."
            )

        vm_name = records[-1].get("vm_name", vm_id)

        # ==========================================
        # EVIDENCE
        # ==========================================

        evidence = {
            "average_cpu": average_cpu,
            "peak_cpu": peak_cpu,
            "minimum_cpu": cpu_stats["minimum"],
            "cpu_measurements": cpu_stats["measurements"],

            "average_ram": average_ram,
            "peak_ram": peak_ram,
            "minimum_ram": (
                ram_stats["minimum"] if ram_stats else None
            ),
            "ram_measurements": (
                ram_stats["measurements"] if ram_stats else 0
            ),

            "average_disk": average_disk,
            "peak_disk": peak_disk,
            "minimum_disk": (
                disk_stats["minimum"] if disk_stats else None
            ),
            "disk_measurements": (
                disk_stats["measurements"] if disk_stats else 0
            ),

            "ram_data_available": ram_stats is not None,
            "disk_data_available": disk_stats is not None,

            "monitoring_hours": round(
                monitoring_duration, 2
            ),

            "measurements_analyzed": cpu_stats["measurements"],

            "metric_source": "synthetic_localstack_cloudwatch"
        }

        recommendation = None

        # ==========================================
        # HIGH CPU UTILIZATION
        # ==========================================

        if average_cpu >= HIGH_CPU_AVERAGE:

            recommendation = {
                "severity": "High",
                "issue": "Consistently High CPU Utilization",
                "recommendation": (
                    "Investigate sustained high CPU utilization."
                ),
                "reason": (
                    f"Average CPU is {average_cpu}% "
                    f"and peak CPU is {peak_cpu}%."
                ),
                "action": (
                    "Review workload demand and investigate "
                    "whether additional CPU capacity is required."
                ),
                "risk": "Elevated"
            }

        # ==========================================
        # HIGH RAM UTILIZATION
        # ==========================================

        elif (
            average_ram is not None
            and (
                average_ram >= HIGH_RAM_AVERAGE
                or peak_ram >= HIGH_RAM_PEAK
            )
        ):

            recommendation = {
                "severity": "High",
                "issue": "High Memory Utilization",
                "recommendation": (
                    "Investigate sustained or peak memory pressure."
                ),
                "reason": (
                    f"Average RAM is {average_ram}% "
                    f"and peak RAM is {peak_ram}%."
                ),
                "action": (
                    "Review memory demand and investigate "
                    "whether additional memory capacity is required."
                ),
                "risk": "Elevated"
            }

        # ==========================================
        # HIGH DISK UTILIZATION
        # ==========================================

        elif (
            average_disk is not None
            and (
                average_disk >= HIGH_DISK_AVERAGE
                or peak_disk >= HIGH_DISK_PEAK
            )
        ):

            recommendation = {
                "severity": "High",
                "issue": "High Disk Utilization",
                "recommendation": (
                    "Investigate high disk space utilization."
                ),
                "reason": (
                    f"Average disk utilization is {average_disk}% "
                    f"and peak disk utilization is {peak_disk}%."
                ),
                "action": (
                    "Review disk consumption, cleanup opportunities "
                    "and storage capacity requirements."
                ),
                "risk": "Elevated"
            }

        # ==========================================
        # RECURRING CPU PRESSURE
        # ==========================================

        elif average_cpu >= MEDIUM_CPU_AVERAGE:

            recommendation = {
                "severity": "Medium",
                "issue": "Recurring High CPU Utilization",
                "recommendation": (
                    "Review recurring CPU pressure."
                ),
                "reason": (
                    f"Average CPU is {average_cpu}% "
                    f"and peak CPU is {peak_cpu}%."
                ),
                "action": (
                    "Investigate workload patterns before "
                    "considering capacity changes."
                ),
                "risk": "Moderate"
            }

        # ==========================================
        # MULTI-METRIC UNDERUTILIZATION
        # ==========================================

        elif (
            average_cpu < 20
            and average_ram is not None
            and average_ram < 30
            and average_disk is not None
            and average_disk < 70
        ):

            recommendation = {
                "severity": "Informational",
                "issue": "Low CPU, RAM and Disk Utilization",
                "recommendation": (
                    "Review possible resource underutilization."
                ),
                "reason": (
                    f"Average CPU: {average_cpu}%, "
                    f"RAM: {average_ram}%, "
                    f"Disk: {average_disk}%."
                ),
                "action": (
                    "Continue collecting historical measurements "
                    "and review workload requirements. "
                    "Do not automatically downsize."
                ),
                "risk": "Insufficient evidence for rightsizing"
            }

        # ==========================================
        # LOW CPU WITH INCOMPLETE METRICS
        # ==========================================

        elif average_cpu < 20:

            recommendation = {
                "severity": "Informational",
                "issue": "Low CPU Utilization",
                "recommendation": (
                    "Continue monitoring resource utilization."
                ),
                "reason": (
                    f"Average CPU is {average_cpu}% "
                    f"and peak CPU is {peak_cpu}%."
                ),
                "action": (
                    "Collect more RAM and disk measurements "
                    "before considering rightsizing."
                ),
                "risk": "Insufficient evidence for rightsizing"
            }

        # ==========================================
        # SAVE RECOMMENDATION
        # ==========================================

        if recommendation:

            recommendation.update({
                "vm_id": vm_id,
                "vm_name": vm_name,
                "confidence": confidence,
                "confidence_reason": confidence_reason,
                "measurements_analyzed": cpu_stats["measurements"],
                "evidence": evidence
            })

            recommendations.append(recommendation)

    return {
        "total_vms_analyzed": len(vm_groups),
        "total_recommendations": len(recommendations),
        "insufficient_data_vms": insufficient_data_vms,
        "metric_type": (
            "CPU, RAM and disk synthetic "
            "LocalStack CloudWatch measurements"
        ),
        "recommendations": recommendations
    }

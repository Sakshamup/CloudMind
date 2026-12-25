
def generate_unified_recommendations(
    historical_analysis,
    cost_analysis,
    anomaly_analysis,
    forecasts,
    resources=None,
    workload_analysis=None
):
    """
    Combine CloudMind analysis results into one recommendation per VM.

    Supports:
    - Simulated CloudMind VMs
    - AWS LocalStack resources
    - Historical workload classification

    AWS metrics:
    - Synthetic CPU utilization
    - Synthetic RAM utilization
    - Synthetic disk utilization

    Workload intelligence:
    - Stable, low-CPU workloads
    - Bursty, variable workloads

    Generates advisory recommendations only.
    Never modifies infrastructure.
    """

    vm_results = {}

    # ------------------------------------------
    # Helper: initialize a VM result
    # ------------------------------------------

    def get_vm_result(vm_id, vm_name):

        if vm_id not in vm_results:

            vm_results[vm_id] = {
                "vm_id": vm_id,
                "vm_name": vm_name,
                "recommendation": (
                    "No immediate optimization action identified."
                ),
                "decision": "Monitor",
                "severity": "Informational",
                "confidence": "Insufficient",
                "estimated_monthly_savings_usd": 0.0,
                "signals": [],
                "evidence": [],
                "warnings": [],
                "requires_manual_review": False
            }

        return vm_results[vm_id]

    # ------------------------------------------
    # 0. Initialize ALL current VMs
    # ------------------------------------------

    for vm in resources or []:

        result = get_vm_result(
            vm["id"],
            vm["name"]
        )

        if vm.get("source") == "aws_localstack":

            cpu = vm.get("cpu_utilization")
            ram = vm.get("ram_utilization")
            disk = vm.get("disk_utilization")

            result["signals"].append("aws_cpu_metric")

            result["evidence"].append({
                "source": "AWS CloudWatch",
                "metric_type": (
                    "Synthetic LocalStack CPU, RAM and disk metrics"
                ),
                "cpu_utilization": cpu,
                "ram_utilization": ram,
                "disk_utilization": disk,
                "instance_type": vm.get("instance_type"),
                "cpu_cores": vm.get("cpu_cores"),
                "memory_gb": vm.get("memory_gb")
            })

            result["warnings"].append(
                "AWS metrics are synthetic LocalStack test measurements, "
                "not actual operating-system telemetry."
            )

    # ------------------------------------------
    # 1. Historical optimization signals
    # ------------------------------------------

    for item in historical_analysis.get("recommendations", []):

        result = get_vm_result(
            item["vm_id"],
            item["vm_name"]
        )

        result["signals"].append("historical_optimization")

        result["evidence"].append({
            "source": "Historical optimizer",
            "issue": item.get("issue"),
            "reason": item.get("reason"),
            "confidence": item.get("confidence"),
            "monitoring_hours": item.get(
                "evidence", {}
            ).get("monitoring_hours", 0),
            "metrics": item.get("evidence", {})
        })

        if item.get("risk"):

            result["warnings"].append(
                "Historical risk: " + item["risk"]
            )

    # ------------------------------------------
    # 2. Cost optimization signals
    # ------------------------------------------

    for item in cost_analysis.get("recommendations", []):

        result = get_vm_result(
            item["vm_id"],
            item["vm_name"]
        )

        result["signals"].append("cost_optimization")

        result["evidence"].append({
            "source": "Cost optimizer",
            "opportunity": item.get("opportunity"),
            "average_cpu": item.get("average_cpu_utilization"),
            "average_ram": item.get("average_ram_utilization"),
            "peak_cpu": item.get("peak_cpu_utilization"),
            "peak_ram": item.get("peak_ram_utilization"),
            "monitoring_hours": item.get(
                "monitoring_duration_hours"
            ),
            "confidence": item.get("confidence")
        })

        result["warnings"].append(
            "Cost estimates use illustrative pricing."
        )

    # ------------------------------------------
    # 3. Anomaly detection signals
    # ------------------------------------------

    for incident in anomaly_analysis.get("incidents", []):

        result = get_vm_result(
            incident["vm_id"],
            incident["vm_name"]
        )

        result["signals"].append("anomaly_detected")

        result["evidence"].append({
            "source": "Anomaly detector",
            "incident_type": incident.get("incident_type"),
            "severity": incident.get("severity"),
            "measurement_count": incident.get("measurement_count"),
            "duration_seconds": incident.get("duration_seconds"),
            "start_time": incident.get("start_time"),
            "end_time": incident.get("end_time")
        })

    # ------------------------------------------
    # 3.5 Workload intelligence signals
    # ------------------------------------------

    workload_analysis = workload_analysis or {}

    # Build a VM name lookup from current resources.
    resource_names = {
        vm["id"]: vm["name"]
        for vm in (resources or [])
    }

    for item in workload_analysis.get("results", []):

        if item.get("status") != "classified":
            continue

        vm_id = item["vm_id"]

        result = get_vm_result(
            vm_id,
            resource_names.get(vm_id, vm_id)
        )

        result["signals"].append("workload_intelligence")

        result["evidence"].append({
            "source": "Workload Intelligence",
            "model": item.get("training_model"),
            "cluster": item.get("cluster"),
            "workload_profile": item.get("workload_profile"),
            "description": item.get("description"),
            "features": item.get("features"),
            "training_silhouette_score": item.get(
                "training_silhouette_score"
            ),
            "evidence_source": item.get("evidence_source")
        })

        result["warnings"].append(
            "Workload classification is based on an Azure-trained "
            "CPU clustering model. Treat it as supporting evidence, "
            "not a standalone resizing decision."
        )

    # ------------------------------------------
    # 4. CPU forecasting signals
    # ------------------------------------------

    for forecast in forecasts:

        if forecast.get("status") != "forecast_available":
            continue

        result = get_vm_result(
            forecast["vm_id"],
            forecast["vm_name"]
        )

        current_cpu = forecast.get("current_cpu")
        predicted_cpu = forecast.get("predicted_cpu")

        if current_cpu is None or predicted_cpu is None:
            continue

        result["signals"].append("cpu_forecast")

        result["evidence"].append({
            "source": "CPU forecasting",
            "current_cpu": current_cpu,
            "predicted_cpu": predicted_cpu,
            "forecast_minutes": forecast.get("forecast_minutes")
        })

        if predicted_cpu >= 85:

            result["warnings"].append(
                "Predicted CPU utilization is high."
            )

    # ------------------------------------------
    # 5. Consolidate decisions
    # ------------------------------------------

    for result in vm_results.values():

        vm_id = result["vm_id"]

        signals = set(result["signals"])

        has_historical = "historical_optimization" in signals
        has_cost = "cost_optimization" in signals
        has_anomaly = "anomaly_detected" in signals
        is_aws_resource = "aws_cpu_metric" in signals

        historical_items = [
            item
            for item in historical_analysis.get("recommendations", [])
            if item["vm_id"] == vm_id
        ]

        cost_items = [
            item
            for item in cost_analysis.get("recommendations", [])
            if item["vm_id"] == vm_id
        ]

        historical_issues = {
            item.get("issue")
            for item in historical_items
        }

        cost_opportunities = {
            item.get("opportunity")
            for item in cost_items
        }

        # --------------------------------------
        # Confidence aggregation
        # --------------------------------------

        confidence_rank = {
            "Insufficient": 0,
            "Preliminary": 1,
            "High": 2
        }

        confidence_values = []

        for item in historical_items:

            value = item.get("confidence", "Insufficient")

            if value in confidence_rank:
                confidence_values.append(value)

        for item in cost_items:

            if item.get("eligible_for_review"):
                confidence_values.append("High")

            else:

                value = item.get("confidence", "Insufficient")

                if value in confidence_rank:
                    confidence_values.append(value)

        if confidence_values:

            result["confidence"] = max(
                confidence_values,
                key=lambda value: confidence_rank[value]
            )

        # --------------------------------------
        # Classify anomaly severity and persistence
        # --------------------------------------

        anomaly_evidence = [
            item
            for item in result["evidence"]
            if item["source"] == "Anomaly detector"
        ]

        sustained_anomaly = any(
            str(item.get("incident_type", "")).lower()
            == "sustained"
            for item in anomaly_evidence
        )

        critical_anomaly = any(
            str(item.get("severity", "")).lower()
            == "critical"
            for item in anomaly_evidence
        )

        high_severity_anomaly = any(
            str(item.get("severity", "")).lower()
            == "high"
            for item in anomaly_evidence
        )

        repeated_anomaly = any(
            (item.get("measurement_count") or 0) >= 3
            or (item.get("duration_seconds") or 0) >= 600
            for item in anomaly_evidence
        )

        actionable_anomaly = (
            sustained_anomaly
            or critical_anomaly
            or high_severity_anomaly
            or repeated_anomaly
        )

        isolated_anomaly = (
            bool(anomaly_evidence)
            and not actionable_anomaly
        )

        # Preserve anomaly information without automatically
        # escalating isolated transient measurements.

        if actionable_anomaly:

            result["warnings"].append(
                "Repeated, sustained or high-severity anomalous "
                "behavior requires investigation."
            )

        elif isolated_anomaly:

            result["warnings"].append(
                "Isolated transient anomaly detected. Continue monitoring "
                "for recurrence before escalating."
            )

        # --------------------------------------
        # Identify forecast risk
        # --------------------------------------

        high_cpu_forecast = any(
            item.get("predicted_cpu", 0) >= 85
            for item in result["evidence"]
            if item["source"] == "CPU forecasting"
        )

        # --------------------------------------
        # AWS CPU, RAM and disk conditions
        # --------------------------------------

        aws_evidence = [
            item
            for item in result["evidence"]
            if item["source"] == "AWS CloudWatch"
        ]

        aws_cpu_values = [
            item.get("cpu_utilization")
            for item in aws_evidence
            if item.get("cpu_utilization") is not None
        ]

        aws_ram_values = [
            item.get("ram_utilization")
            for item in aws_evidence
            if item.get("ram_utilization") is not None
        ]

        aws_disk_values = [
            item.get("disk_utilization")
            for item in aws_evidence
            if item.get("disk_utilization") is not None
        ]

        aws_high_cpu = any(
            value >= 85 for value in aws_cpu_values
        )

        aws_high_ram = any(
            value >= 90 for value in aws_ram_values
        )

        aws_high_disk = any(
            value >= 90 for value in aws_disk_values
        )

        aws_low_cpu = (
            bool(aws_cpu_values)
            and all(value < 20 for value in aws_cpu_values)
        )

        aws_low_ram = (
            bool(aws_ram_values)
            and all(value < 30 for value in aws_ram_values)
        )

        aws_low_disk = (
            bool(aws_disk_values)
            and all(value < 70 for value in aws_disk_values)
        )

        aws_multi_metric_underutilization = (
            aws_low_cpu
            and aws_low_ram
            and aws_low_disk
        )

        # --------------------------------------
        # Identify optimization conditions
        # --------------------------------------

        historical_overload = bool(
            historical_issues.intersection({
                "Sustained Resource Overload",
                "Consistently High Resource Utilization"
            })
        )

        sustained_underutilization = bool(
            historical_issues.intersection({
                "Sustained Resource Underutilization",
                "Low CPU, RAM and Disk Utilization"
            })
        )

        cost_capacity_review = (
            "Capacity review required"
            in cost_opportunities
        )

        strong_downsize_candidate = (
            "Strong downsizing candidate"
            in cost_opportunities
        )

        possible_downsize_candidate = (
            "Possible downsizing candidate"
            in cost_opportunities
        )

        eligible_for_savings = any(
            item.get("eligible_for_review")
            for item in cost_items
        )

        # --------------------------------------
        # Priority 1: Serious anomaly
        # --------------------------------------

        if actionable_anomaly:

            result["decision"] = "Investigate"

            result["recommendation"] = (
                "Investigate repeated, sustained or high-severity "
                "resource anomalies."
            )

            result["severity"] = (
                "Critical" if critical_anomaly
                else "High" if (
                    sustained_anomaly or high_severity_anomaly
                )
                else "Medium"
            )

            result["requires_manual_review"] = True

        # --------------------------------------
        # Priority 2: High predicted CPU
        # --------------------------------------

        elif high_cpu_forecast:

            result["decision"] = "Capacity Investigation"

            result["recommendation"] = (
                "Investigate predicted high CPU demand."
            )

            result["severity"] = "High"
            result["requires_manual_review"] = True

        # --------------------------------------
        # Priority 3: AWS high resource utilization
        # --------------------------------------

        elif is_aws_resource and (
            aws_high_cpu or aws_high_ram or aws_high_disk
        ):

            result["decision"] = "Capacity Investigation"

            high_metrics = []

            if aws_high_cpu:
                high_metrics.append("CPU")

            if aws_high_ram:
                high_metrics.append("RAM")

            if aws_high_disk:
                high_metrics.append("Disk")

            result["recommendation"] = (
                "High AWS resource utilization detected in "
                + ", ".join(high_metrics)
                + ". Investigate workload demand and capacity."
            )

            result["severity"] = "High"
            result["requires_manual_review"] = True

        # --------------------------------------
        # Priority 4: Historical overload
        # --------------------------------------

        elif historical_overload:

            result["decision"] = "Capacity Review"

            result["recommendation"] = (
                "Review CPU and RAM capacity against sustained demand."
            )

            result["severity"] = (
                "Critical"
                if "Sustained Resource Overload" in historical_issues
                else "High"
            )

            result["requires_manual_review"] = True

        # --------------------------------------
        # Priority 5: Cost capacity warning
        # --------------------------------------

        elif cost_capacity_review:

            result["decision"] = "Capacity Review"

            result["recommendation"] = (
                "Review resource capacity and recent utilization peaks."
            )

            result["severity"] = "High"
            result["requires_manual_review"] = True

        # --------------------------------------
        # Priority 6: AWS underutilization observation
        # --------------------------------------

        elif (
            is_aws_resource
            and (
                aws_multi_metric_underutilization
                or aws_low_cpu
                or "Low CPU, RAM and Disk Utilization"
                in historical_issues
            )
            and not has_cost
        ):

            result["decision"] = "Continue Monitoring"

            result["recommendation"] = (
                "Low AWS resource utilization detected. "
                "Continue collecting historical CPU, RAM and disk "
                "measurements before considering instance downsizing."
            )

            result["severity"] = "Informational"
            result["requires_manual_review"] = False

        # --------------------------------------
        # Priority 7: Downsizing review
        # --------------------------------------

        elif (
            sustained_underutilization
            and strong_downsize_candidate
        ):

            if (
                result["confidence"] == "High"
                and eligible_for_savings
            ):

                result["decision"] = "Downsizing Review"

                result["recommendation"] = (
                    "Strong historical underutilization detected. "
                    "Review a smaller instance configuration."
                )

                result["severity"] = "Medium"

                result["estimated_monthly_savings_usd"] = sum(
                    float(item.get(
                        "estimated_monthly_savings_usd", 0
                    ) or 0)
                    for item in cost_items
                    if item.get("eligible_for_review")
                )

            else:

                result["decision"] = "Continue Monitoring"

                result["recommendation"] = (
                    "Underutilization detected, but more historical "
                    "evidence is needed before downsizing."
                )

                result["severity"] = "Informational"

        # --------------------------------------
        # Priority 8: Other underutilization
        # --------------------------------------

        elif (
            sustained_underutilization
            or strong_downsize_candidate
            or possible_downsize_candidate
        ):

            result["decision"] = "Underutilization Review"

            result["recommendation"] = (
                "Potential resource waste detected. "
                "Review utilization and peak demand before resizing."
            )

            result["severity"] = "Medium"
            result["requires_manual_review"] = True

        # --------------------------------------
        # Priority 9: No actionable issue
        # --------------------------------------

        else:

            result["decision"] = "Monitor"

            result["recommendation"] = (
                "No immediate optimization action identified."
            )

            result["severity"] = "Informational"

        # --------------------------------------
        # Confidence and safety checks
        # --------------------------------------

        if not has_historical and not has_cost:

            result["confidence"] = "Insufficient"

            if not has_anomaly:

                result["warnings"].append(
                    "Historical optimization evidence is unavailable."
                )

        if has_anomaly and not has_historical and not has_cost:

            result["confidence"] = "Insufficient"

        if is_aws_resource and not has_historical and not has_cost:

            result["confidence"] = "Insufficient"

        # Never report savings outside a valid downsizing review.

        if result["decision"] != "Downsizing Review":

            result["estimated_monthly_savings_usd"] = 0.0

        # --------------------------------------
        # Remove duplicate signals and warnings
        # --------------------------------------

        result["signals"] = list(
            dict.fromkeys(result["signals"])
        )

        result["warnings"] = list(
            dict.fromkeys(result["warnings"])
        )

        result["estimated_monthly_savings_usd"] = round(
            float(result["estimated_monthly_savings_usd"]),
            2
        )

    # ------------------------------------------
    # 6. Summary
    # ------------------------------------------

    recommendations = list(vm_results.values())

    total_savings = sum(
        item["estimated_monthly_savings_usd"]
        for item in recommendations
    )

    return {
        "total_vms_analyzed": len(recommendations),
        "total_recommendations": len(recommendations),

        "downsizing_reviews": sum(
            1 for item in recommendations
            if item["decision"] == "Downsizing Review"
        ),

        "capacity_reviews": sum(
            1 for item in recommendations
            if item["decision"] in [
                "Capacity Review",
                "Capacity Investigation"
            ]
        ),

        "investigations": sum(
            1 for item in recommendations
            if item["decision"] == "Investigate"
        ),

        "manual_reviews_required": sum(
            1 for item in recommendations
            if item["requires_manual_review"]
        ),

        "estimated_monthly_savings_usd": round(
            total_savings,
            2
        ),

        "currency": "USD",

        "pricing_note": (
            "Savings estimates are illustrative and are not "
            "verified cloud-provider prices."
        ),

        "recommendations": recommendations
    }

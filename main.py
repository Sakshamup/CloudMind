
import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, HTTPException, Body
from fastapi.staticfiles import StaticFiles

from ai_services.workload_intelligence import classify_workload
from database import CURRENT_SIMULATOR_SOURCE

from ai_services.root_cause_analyzer import analyze_all_incidents
from ai_services.cloud_advisor import ask_cloud_advisor
from ai_services.ai_orchestrator import generate_ai_overview

from unified_optimizer import generate_unified_recommendations
from anomaly_detector import detect_resource_anomalies
from simulator import generate_virtual_machines
from aws_connector import AWSConnector

from optimizer import (
    analyze_resources,
    analyze_historical_resources
)

from ai_services.cost_intelligence import (
    analyze_cloud_costs,
    generate_cost_report
)

from aws_historical_optimizer import (
    analyze_aws_historical_resources
)

from cost_optimizer import analyze_historical_cost_optimization

from database import (
    save_resource_metrics,
    save_aws_resource_metrics,
    get_historical_metrics,
    get_aws_historical_metrics,
    get_vm_cpu_history
)

from forecasting import predict_cpu


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CloudMind")

MONITORING_INTERVAL = 300

AWS_DATA_SOURCE = (
    "LocalStack EC2 and synthetic CloudWatch CPU, RAM and disk metrics"
)

AWS_METRIC_TYPE = (
    "Synthetic LocalStack CPU, RAM and disk measurements"
)


# ==========================================
# SIMULATOR BACKGROUND MONITORING
# ==========================================

async def monitoring_loop():

    while True:

        try:

            resources = generate_virtual_machines()

            result = await asyncio.to_thread(
                save_resource_metrics,
                resources
            )

            logger.info(
                "Simulator monitoring snapshot saved: %s",
                result
            )

        except Exception:

            logger.exception(
                "Simulator monitoring cycle failed"
            )

        await asyncio.sleep(MONITORING_INTERVAL)


# ==========================================
# AWS MONITORING COLLECTION
# ==========================================

def collect_aws_metrics():

    connector = AWSConnector()

    resources = connector.get_resources()

    result = save_aws_resource_metrics(resources)

    return {
        "resources_discovered": len(resources),
        **result
    }


async def aws_monitoring_loop():

    while True:

        try:

            result = await asyncio.to_thread(
                collect_aws_metrics
            )

            logger.info(
                "AWS monitoring snapshot saved: %s",
                result
            )

        except Exception:

            logger.exception(
                "AWS monitoring cycle failed. "
                "Check LocalStack availability."
            )

        await asyncio.sleep(MONITORING_INTERVAL)


# ==========================================
# APPLICATION LIFESPAN
# ==========================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    simulator_task = asyncio.create_task(
        monitoring_loop()
    )

    aws_task = asyncio.create_task(
        aws_monitoring_loop()
    )

    logger.info("CloudMind simulator monitoring started")
    logger.info("CloudMind AWS monitoring started")

    try:

        yield

    finally:

        simulator_task.cancel()
        aws_task.cancel()

        for task in [simulator_task, aws_task]:

            try:
                await task

            except asyncio.CancelledError:
                pass

        logger.info("CloudMind background monitoring stopped")


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="CloudMind",
    description="Intelligent Cloud Resource Optimization Platform",
    version="1.0.0",
    lifespan=lifespan
)


# ==========================================
# HOME API
# ==========================================

@app.get("/api")
def api_home():

    return {
        "message": "CloudMind API is running"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


# ==========================================
# CURRENT SIMULATED RESOURCES
# ==========================================

@app.get("/api/resources")
def get_resources():

    resources = generate_virtual_machines()

    return {
        "total_resources": len(resources),
        "resources": resources
    }


# ==========================================
# AWS LOCALSTACK RESOURCES
# ==========================================

@app.get("/api/aws/resources")
def get_aws_resources():

    try:

        resources = AWSConnector().get_resources()

        return {
            "platform": "AWS",
            "environment": "LocalStack",
            "data_source": AWS_DATA_SOURCE,
            "metric_type": AWS_METRIC_TYPE,
            "total_resources": len(resources),
            "resources": resources
        }

    except Exception as error:

        logger.exception("AWS resource discovery failed")

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve AWS resources. Check LocalStack."
        ) from error


# ==========================================
# AWS HISTORICAL ANALYSIS HELPER
# ==========================================

def get_aws_historical_analysis():

    history = get_aws_historical_metrics(limit=5000)

    analysis = analyze_aws_historical_resources(history)

    return history, analysis


# ==========================================
# AWS LOCALSTACK OPTIMIZATION
# ==========================================

@app.get("/api/aws/optimization")
def get_aws_optimization():

    try:

        resources = AWSConnector().get_resources()

        history, historical_analysis = (
            get_aws_historical_analysis()
        )

        empty_cost_analysis = {
            "recommendations": []
        }

        empty_anomaly_analysis = {
            "incidents": []
        }

        unified_analysis = generate_unified_recommendations(
            historical_analysis=historical_analysis,
            cost_analysis=empty_cost_analysis,
            anomaly_analysis=empty_anomaly_analysis,
            forecasts=[],
            resources=resources
        )

        return {
            "platform": "AWS",
            "environment": "LocalStack",
            "engine": "CloudMind Unified Optimization Engine",
            "data_source": AWS_DATA_SOURCE,
            "metric_type": AWS_METRIC_TYPE,
            "historical_data_available": len(history) > 0,
            "historical_records_analyzed": len(history),
            "forecasting_available": False,
            "real_aws_billing_data": False,
            "automatic_infrastructure_changes": False,
            "recommendations_are_advisory": True,
            "historical_analysis": historical_analysis,
            "analysis": unified_analysis
        }

    except Exception as error:

        logger.exception("AWS optimization failed")

        raise HTTPException(
            status_code=503,
            detail=(
                "AWS optimization failed. "
                "Check LocalStack, Supabase and connector configuration."
            )
        ) from error


# ==========================================
# AWS HISTORICAL MONITORING
# ==========================================

@app.get("/api/aws/history")
def get_aws_history(limit: int = 1000):

    limit = max(1, min(limit, 5000))

    try:

        history = get_aws_historical_metrics(limit=limit)

        return {
            "platform": "AWS",
            "environment": "LocalStack",
            "data_source": (
                "Supabase AWS historical metrics from synthetic "
                "LocalStack CloudWatch measurements"
            ),
            "metric_type": AWS_METRIC_TYPE,
            "monitoring_interval_seconds": MONITORING_INTERVAL,
            "total_records": len(history),
            "history": history
        }

    except Exception as error:

        logger.exception("AWS historical metrics retrieval failed")

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve AWS historical metrics from Supabase."
        ) from error


# ==========================================
# AWS HISTORICAL OPTIMIZATION
# ==========================================

@app.get("/api/aws/historical-optimization")
def get_aws_historical_optimization():

    try:

        history, analysis = get_aws_historical_analysis()

        return {
            "platform": "AWS",
            "environment": "LocalStack",
            "data_source": "Supabase AWS historical metrics",
            "metric_type": AWS_METRIC_TYPE,
            "total_historical_records": len(history),
            "analysis": analysis
        }

    except Exception as error:

        logger.exception("AWS historical optimization failed")

        raise HTTPException(
            status_code=503,
            detail="Unable to analyze AWS historical metrics."
        ) from error


# ==========================================
# AWS MONITORING INFORMATION
# ==========================================

@app.get("/api/aws/monitoring")
def get_aws_monitoring_status():

    try:

        history = get_aws_historical_metrics(limit=1)

        latest_record = history[0] if history else None

        latest_timestamp = None

        if latest_record:

            latest_timestamp = (
                latest_record
                .get("metric_snapshots", {})
                .get("recorded_at")
            )

        return {
            "platform": "AWS",
            "environment": "LocalStack",
            "monitoring_interval_seconds": MONITORING_INTERVAL,
            "data_source": AWS_DATA_SOURCE,
            "metric_type": AWS_METRIC_TYPE,
            "monitoring_configured": True,
            "latest_record_available": latest_record is not None,
            "latest_recorded_at": latest_timestamp,
            "historical_records_available": latest_record is not None
        }

    except Exception as error:

        logger.exception("AWS monitoring status retrieval failed")

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve AWS monitoring status."
        ) from error


# ==========================================
# CURRENT SIMULATOR OPTIMIZATION
# ==========================================

@app.get("/api/optimization")
def get_optimization():

    resources = generate_virtual_machines()

    return analyze_resources(resources)


# ==========================================
# DASHBOARD DATA
# ==========================================

@app.get("/api/dashboard")
def get_dashboard():

    resources = generate_virtual_machines()

    optimization = analyze_resources(resources)

    return {
        "total_resources": len(resources),
        "resources": resources,
        "optimization": optimization
    }


# ==========================================
# SIMULATOR HISTORICAL METRICS
# ==========================================

@app.get("/api/history")
def get_history(limit: int = 100):

    limit = max(1, min(limit, 1000))

    history = get_historical_metrics(limit)

    return {
        "total_records": len(history),
        "history": history
    }


# ==========================================
# SIMULATOR HISTORICAL OPTIMIZATION
# ==========================================

@app.get("/api/optimization/historical")
def get_historical_optimization():

    history = get_historical_metrics(limit=1000)

    analysis = analyze_historical_resources(history)

    return {
        "data_source": "Supabase simulator historical metrics",
        "total_historical_records": len(history),
        "analysis": analysis
    }


# ==========================================
# COST OPTIMIZATION
# ==========================================

@app.get("/api/cost-optimization")
def get_cost_optimization():

    history = get_historical_metrics(limit=1000)

    analysis = analyze_historical_cost_optimization(history)

    return {
        "data_source": "Supabase simulator historical metrics",
        "total_historical_records": len(history),
        "analysis": analysis
    }


# ==========================================
# AI COST INTELLIGENCE
# ==========================================

@app.get("/api/ai/cost-intelligence")
async def get_ai_cost_intelligence():

    try:

        cost_context = await asyncio.to_thread(
            get_cost_optimization
        )

        result = await asyncio.to_thread(
            analyze_cloud_costs,
            cost_context
        )

        if not result.get("success"):

            raise HTTPException(
                status_code=503,
                detail=result.get(
                    "error",
                    "AI cost analysis failed."
                )
            )

        return {
            "platform": "CloudMind",
            "feature": "AI Cost Intelligence",
            "source": "Existing CloudMind Cost Optimizer",
            "real_aws_billing_data": False,
            "result": result
        }

    except HTTPException:
        raise

    except Exception as error:

        logger.exception("AI Cost Intelligence failed")

        raise HTTPException(
            status_code=503,
            detail="AI Cost Intelligence is currently unavailable."
        ) from error


# ==========================================
# AI COST REPORT
# ==========================================

@app.get("/api/ai/cost-report")
async def get_ai_cost_report():

    try:

        cost_context = await asyncio.to_thread(
            get_cost_optimization
        )

        result = await asyncio.to_thread(
            generate_cost_report,
            cost_context
        )

        if not result.get("success"):

            raise HTTPException(
                status_code=503,
                detail=result.get(
                    "error",
                    "Cost report generation failed."
                )
            )

        return {
            "platform": "CloudMind",
            "feature": "AI Generated Cost Report",
            "real_aws_billing_data": False,
            "result": result
        }

    except HTTPException:
        raise

    except Exception as error:

        logger.exception("AI Cost Report generation failed")

        raise HTTPException(
            status_code=503,
            detail="AI Cost Report is currently unavailable."
        ) from error


# ==========================================
# UNIFIED AI INTELLIGENCE
# ==========================================

@app.get("/api/ai/overview")
async def get_ai_overview():

    try:

        unified_data = await asyncio.to_thread(
            get_unified_optimization
        )

        cost_data = await asyncio.to_thread(
            get_cost_optimization
        )

        anomaly_data = await asyncio.to_thread(
            get_anomalies
        )

        cloudmind_context = {
            "unified_optimization": unified_data,
            "cost_intelligence": cost_data,
            "anomaly_detection": anomaly_data,

            "capabilities": {
                "cloud_advisor": (
                    "Available through /api/ai/advisor"
                ),
                "root_cause_analysis": (
                    "Available through /api/ai/root-cause"
                ),
                "workload_intelligence": (
                    "Included in unified optimization"
                ),
                "cost_intelligence": (
                    "Available through /api/ai/cost-intelligence"
                )
            },

            "data_limitations": {
                "real_aws_billing_data": False,
                "aws_metrics_are_synthetic": True,
                "automatic_infrastructure_changes": False
            }
        }

        result = await asyncio.to_thread(
            generate_ai_overview,
            cloudmind_context
        )

        if not result.get("success"):

            raise HTTPException(
                status_code=503,
                detail=result.get(
                    "error",
                    "Unified AI overview generation failed."
                )
            )

        return {
            "platform": "CloudMind",
            "feature": "Unified AI Intelligence",
            "context_resources": unified_data.get(
                "total_resources", 0
            ),
            "result": result
        }

    except HTTPException:
        raise

    except Exception as error:

        logger.exception(
            "Unified AI Intelligence failed"
        )

        raise HTTPException(
            status_code=503,
            detail="Unified AI Intelligence is currently unavailable."
        ) from error


# ==========================================
# ANOMALY DETECTION
# ==========================================

@app.get("/api/anomalies")
def get_anomalies():

    history = get_historical_metrics(limit=1000)

    analysis = detect_resource_anomalies(history)

    return {
        "total_historical_records": len(history),
        "analysis": analysis
    }


# ==========================================
# AI ROOT CAUSE ANALYSIS
# ==========================================

@app.get("/api/ai/root-cause")
async def get_ai_root_cause_analysis(
    incident_id: str | None = None
):

    try:

        history = await asyncio.to_thread(
            get_historical_metrics,
            limit=1000
        )

        anomaly_analysis = await asyncio.to_thread(
            detect_resource_anomalies,
            history
        )

        if incident_id:

            matching = [
                item
                for item in anomaly_analysis.get("incidents", [])
                if item.get("incident_id") == incident_id
            ]

            if not matching:

                raise HTTPException(
                    status_code=404,
                    detail=f"Incident '{incident_id}' not found."
                )

        root_cause_analysis = await asyncio.to_thread(
            analyze_all_incidents,
            anomaly_analysis,
            history,
            incident_id
        )

        return {
            "platform": "CloudMind",
            "feature": "AI Root Cause Analysis",
            "ai_provider": "Groq",
            "detection_engine": (
                "Chronological Isolation Forest + "
                "Baseline Deviation"
            ),
            "selected_incident_id": incident_id,
            "total_historical_records": len(history),
            "detected_incidents": anomaly_analysis.get(
                "total_incidents_detected", 0
            ),
            "analysis": root_cause_analysis,
            "automatic_remediation": False
        }

    except HTTPException:
        raise

    except Exception as error:

        logger.exception(
            "AI Root Cause Analysis failed"
        )

        raise HTTPException(
            status_code=503,
            detail="AI Root Cause Analysis is currently unavailable."
        ) from error


# ==========================================
# CPU FORECASTING
# ==========================================

def parse_recorded_time(record):

    snapshot = record["metric_snapshots"]

    timestamp = snapshot["recorded_at"]

    return datetime.fromisoformat(
        timestamp.replace("Z", "+00:00")
    )


def has_valid_sampling_interval(records):

    for index in range(1, len(records)):

        previous_time = parse_recorded_time(
            records[index - 1]
        )

        current_time = parse_recorded_time(
            records[index]
        )

        interval = (
            current_time - previous_time
        ).total_seconds()

        if not 270 <= interval <= 360:
            return False

    return True


@app.get("/api/forecasting")
def get_cpu_forecasting():

    resources = generate_virtual_machines()

    forecasts = []

    for vm in resources:

        history = get_vm_cpu_history(
            vm_id=vm["id"],
            limit=4
        )

        if len(history) < 4:

            forecasts.append({
                "vm_id": vm["id"],
                "vm_name": vm["name"],
                "status": "collecting_history",
                "message": "Waiting for four CPU measurements."
            })

            continue

        required_fields = [
            "cpu_utilization",
            "min_cpu",
            "max_cpu"
        ]

        if any(
            record.get(field) is None
            for record in history
            for field in required_fields
        ):

            forecasts.append({
                "vm_id": vm["id"],
                "vm_name": vm["name"],
                "status": "collecting_history",
                "message": "Waiting for complete CPU measurements."
            })

            continue

        if not has_valid_sampling_interval(history):

            forecasts.append({
                "vm_id": vm["id"],
                "vm_name": vm["name"],
                "status": "waiting_for_valid_intervals",
                "message": "Waiting for consecutive five-minute measurements."
            })

            continue

        current = history[-1]

        prediction = predict_cpu(
            avg_cpu=float(current["cpu_utilization"]),
            min_cpu=float(current["min_cpu"]),
            max_cpu=float(current["max_cpu"]),
            cpu_lag_1=float(history[-2]["cpu_utilization"]),
            cpu_lag_2=float(history[-3]["cpu_utilization"]),
            cpu_lag_3=float(history[-4]["cpu_utilization"])
        )

        forecasts.append({
            "vm_id": vm["id"],
            "vm_name": vm["name"],
            "status": "forecast_available",
            "current_cpu": float(current["cpu_utilization"]),
            "predicted_cpu": prediction,
            "forecast_minutes": 15
        })

    available_forecasts = [
        item for item in forecasts
        if item["status"] == "forecast_available"
    ]

    return {
        "data_source": "CloudMind simulated VM monitoring",
        "forecast_horizon_minutes": 15,
        "total_vms": len(forecasts),
        "available_forecasts": len(available_forecasts),
        "forecasts": forecasts
    }


# ==========================================
# COMBINED UNIFIED OPTIMIZATION
# ==========================================

@app.get("/api/optimization/unified")
def get_unified_optimization():

    # ==========================================
    # SIMULATOR DATA
    # ==========================================

    simulator_history = get_historical_metrics(limit=1000)

    simulator_historical_analysis = (
        analyze_historical_resources(simulator_history)
    )

    cost_analysis = analyze_historical_cost_optimization(
        simulator_history
    )

    anomaly_analysis = detect_resource_anomalies(
        simulator_history
    )

    forecasting_data = get_cpu_forecasting()

    forecasts = forecasting_data.get("forecasts", [])

    simulator_resources = generate_virtual_machines()

    # ==========================================
    # WORKLOAD INTELLIGENCE
    # ==========================================

    workload_results = []

    for vm in simulator_resources:

        history = get_vm_cpu_history(
            vm_id=vm["id"],
            limit=100,
            source=CURRENT_SIMULATOR_SOURCE
        )

        workload_result = classify_workload(
            vm["id"],
            history
        )

        workload_results.append(workload_result)

    workload_analysis = {
        "total_resources": len(workload_results),
        "classified": sum(
            item["status"] == "classified"
            for item in workload_results
        ),
        "insufficient_history": sum(
            item["status"] == "insufficient_history"
            for item in workload_results
        ),
        "results": workload_results
    }

    # ==========================================
    # AWS LOCALSTACK DATA
    # ==========================================

    try:
        aws_resources = AWSConnector().get_resources()
    except Exception as exc:
        logger.warning(
            "LocalStack AWS resources unavailable; "
            "continuing with historical AWS data and simulator resources. Error: %s",
            exc
        )
        aws_resources = []

    aws_history, aws_historical_analysis = (
        get_aws_historical_analysis()
    )

    # ==========================================
    # COMBINE RESOURCES
    # ==========================================

    combined_resources = (
        simulator_resources + aws_resources
    )

    combined_historical_recommendations = (
        simulator_historical_analysis.get("recommendations", [])
        + aws_historical_analysis.get("recommendations", [])
    )

    combined_historical_analysis = {
        "total_vms_analyzed": (
            simulator_historical_analysis.get(
                "total_vms_analyzed", 0
            )
            + aws_historical_analysis.get(
                "total_vms_analyzed", 0
            )
        ),
        "total_recommendations": len(
            combined_historical_recommendations
        ),
        "recommendations": combined_historical_recommendations
    }

    # ==========================================
    # UNIFIED OPTIMIZATION ENGINE
    # ==========================================

    unified_analysis = generate_unified_recommendations(
        historical_analysis=combined_historical_analysis,
        cost_analysis=cost_analysis,
        anomaly_analysis=anomaly_analysis,
        forecasts=forecasts,
        resources=combined_resources,
        workload_analysis=workload_analysis
    )

    # ==========================================
    # RESPONSE
    # ==========================================

    return {
        "platform": "CloudMind",
        "engine": "Unified Optimization Engine",

        "data_sources": [
            "Supabase simulator historical metrics",
            "Supabase AWS LocalStack historical metrics",
            "Synthetic LocalStack CloudWatch CPU, RAM and disk metrics",
            "CloudMind V5.1 Azure-trained workload clustering model"
        ],

        "metric_types": {
            "simulator": "Simulated CPU and RAM measurements",
            "aws": "Synthetic LocalStack CPU, RAM and disk measurements"
        },

        "simulator_historical_records": len(simulator_history),
        "aws_historical_records": len(aws_history),

        "simulator_resources": len(simulator_resources),
        "aws_resources": len(aws_resources),
        "total_resources": len(combined_resources),

        "forecasting_vms_available": forecasting_data.get(
            "available_forecasts", 0
        ),

        "workload_intelligence": {
            "total_resources": workload_analysis["total_resources"],
            "classified": workload_analysis["classified"],
            "insufficient_history": workload_analysis["insufficient_history"],
            "training_model": "CloudMind V5.1 KMeans",
            "training_dataset": "Azure CPU dataset",
            "aws_classification": False
        },

        "real_aws_billing_data": False,
        "automatic_infrastructure_changes": False,
        "recommendations_are_advisory": True,

        "analysis": unified_analysis
    }


# ==========================================
# AI CLOUD ADVISOR
# ==========================================

@app.post("/api/ai/advisor")
async def get_ai_cloud_advice(payload: dict = Body(...)):

    question = payload.get("question", "")

    if not isinstance(question, str) or not question.strip():

        raise HTTPException(
            status_code=400,
            detail="Please provide a valid question."
        )

    try:

        cloudmind_context = await asyncio.to_thread(
            get_unified_optimization
        )

        result = await asyncio.to_thread(
            ask_cloud_advisor,
            question,
            cloudmind_context
        )

        if not result.get("success"):

            raise HTTPException(
                status_code=503,
                detail=result.get(
                    "error",
                    "AI Cloud Advisor is unavailable."
                )
            )

        return {
            "platform": "CloudMind",
            "feature": "AI Cloud Advisor",
            "context_source": "Unified Optimization Engine",
            "context_resources": cloudmind_context.get(
                "total_resources", 0
            ),
            "response": result
        }

    except HTTPException:
        raise

    except Exception as error:

        logger.exception("AI Cloud Advisor failed")

        raise HTTPException(
            status_code=503,
            detail="AI Cloud Advisor is currently unavailable."
        ) from error


# ==========================================
# WORKLOAD INTELLIGENCE
# ==========================================

@app.get("/api/workload-intelligence/{vm_id}")
async def get_workload_intelligence(vm_id: str):

    try:

        history = await asyncio.to_thread(
            get_vm_cpu_history,
            vm_id,
            limit=100,
            source=CURRENT_SIMULATOR_SOURCE
        )

        result = classify_workload(vm_id, history)

        return {
            "success": True,
            "workload_intelligence": result
        }

    except Exception as error:

        logger.exception(
            "Workload intelligence failed for %s",
            vm_id
        )

        return {
            "success": False,
            "vm_id": vm_id,
            "error": str(error)
        }


# ==========================================
# SERVE FRONTEND
# ==========================================

app.mount(
    "/",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)

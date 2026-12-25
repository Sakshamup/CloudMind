# ☁️ CloudMind — AI-Powered Cloud Resource Monitoring & Optimization

**Monitor. Analyze. Optimize. Understand your cloud infrastructure with AI.**

CloudMind is an AI-powered cloud resource monitoring and optimization platform designed to help users understand infrastructure utilization, identify unusual behavior, analyze potential root causes, forecast resource usage, and discover optimization opportunities.

It combines a Python-based backend, machine learning models, persistent historical data, cloud-service simulation, and Generative AI to provide a unified cloud intelligence dashboard.

> **Important — Simulation and infrastructure disclaimer**
>
> CloudMind is a portfolio and demonstration project. It does **not** currently monitor or manage real AWS, Azure, or Google Cloud infrastructure.
>
> - Virtual machines and their resource metrics are simulated by CloudMind.
> - AWS-compatible infrastructure functionality is developed using LocalStack for local experimentation.
> - LocalStack provides an AWS-like development environment; it is not the actual AWS cloud.
> - Cost calculations use illustrative pricing assumptions, not actual cloud invoices.
> - The deployed Render instance does not run LocalStack or connect to real AWS infrastructure.
> - Recommendations are advisory only. CloudMind does not automatically modify or terminate infrastructure.

---

## 📌 Table of Contents

1. [Project Overview](#-project-overview)
2. [Why CloudMind?](#-why-cloudmind)
3. [Key Features](#-key-features)
4. [Dashboard Modules](#-dashboard-modules)
5. [AI Capabilities](#-ai-capabilities)
6. [System Architecture](#-system-architecture)
7. [Technology Stack](#-technology-stack)
8. [Infrastructure and Simulation](#-infrastructure-and-simulation)
9. [How to Use CloudMind](#-how-to-use-cloudmind)
10. [Installation and Local Setup](#-installation-and-local-setup)
11. [Environment Variables](#-environment-variables)
12. [API Documentation](#-api-documentation)
13. [Machine Learning Components](#-machine-learning-components)
14. [Deployment](#-deployment)
15. [Limitations and Future Improvements](#-limitations-and-future-improvements)
16. [Project Structure](#-project-structure)
17. [Disclaimer](#-disclaimer)

---

## 🚀 Project Overview

CloudMind brings cloud resource monitoring, machine learning-based analysis, optimization recommendations, and Generative AI into a single dashboard.

Traditional infrastructure monitoring tools primarily present metrics and alerts. CloudMind takes this further by combining historical resource analysis with AI-powered explanations and recommendations.

The platform is designed to answer questions such as:

- Which virtual machines are consuming excessive resources?
- Are CPU, memory, or disk utilization behaving unusually?
- Which resources may be over-provisioned?
- What could be causing a performance anomaly?
- How might CPU utilization change over the next 15 minutes?
- Which workloads appear to be compute-intensive, memory-intensive, or balanced?
- What optimization opportunities could reduce estimated infrastructure costs?
- What should an administrator investigate next?

CloudMind combines deterministic analysis, machine learning, and Generative AI to help answer these questions.

**Project type:** AI / Machine Learning / Cloud Computing / Full-Stack Development

---

## 🎯 Why CloudMind?

Managing cloud infrastructure involves more than simply checking CPU and memory usage.

Organizations need to understand resource utilization, detect abnormal behavior, investigate performance issues, estimate costs, and make informed infrastructure decisions.

CloudMind explores how AI and machine learning can support these activities through:

- Centralized resource monitoring.
- Historical utilization analysis.
- Anomaly detection.
- Time-series forecasting.
- Workload classification.
- Cost optimization.
- AI-powered root cause analysis.
- Natural-language cloud assistance.

The project provides an accessible environment for demonstrating these capabilities without requiring a paid cloud infrastructure account.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| Resource Monitoring | Monitor CPU, memory, and disk utilization across simulated virtual machines. |
| Historical Analysis | Store and analyze historical resource utilization data. |
| Resource Optimization | Identify potential over-utilization and under-utilization. |
| Cost Intelligence | Estimate infrastructure costs and identify possible savings. |
| Anomaly Detection | Detect unusual resource utilization patterns using machine learning. |
| CPU Forecasting | Generate short-term CPU utilization forecasts. |
| Workload Intelligence | Classify workloads based on their resource utilization characteristics. |
| Root Cause Analysis | Use AI to investigate selected incidents and explain possible causes. |
| AI Cloud Advisor | Ask natural-language questions about cloud infrastructure. |
| Unified Optimization | Combine resource, historical, workload, cost, and AI insights into a unified view. |

---

## 📊 Dashboard Modules

CloudMind contains ten main dashboard sections.

### 1. Overview Dashboard

Provides a centralized overview of the simulated cloud environment.

It brings together resource information, utilization indicators, monitoring summaries, and optimization insights.

The overview helps users quickly understand the current state of the environment.

### 2. Cloud Resources

Displays the virtual machines and their resource information.

Users can inspect resource characteristics and utilization, including:

- CPU utilization.
- Memory utilization.
- Disk utilization.
- Resource identification.
- Individual VM information.

The current environment uses simulated virtual machines rather than actual EC2 instances.

### 3. Monitoring

Provides resource monitoring and utilization visualization.

It helps users understand resource consumption and observe how utilization changes over time.

Metrics include CPU, memory, and disk utilization.

The dashboard uses simulated monitoring data and historical records.

### 4. Optimization Center

Analyzes resource utilization and historical behavior to identify optimization opportunities.

Potential findings include:

- Underutilized resources.
- Overutilized resources.
- Potential resource allocation improvements.
- Opportunities to improve infrastructure efficiency.

Recommendations are informational. No infrastructure changes are executed automatically.

### 5. Workload Intelligence

Uses machine learning to analyze resource utilization patterns and classify workloads.

The purpose is to understand the resource characteristics of individual virtual machines.

Workload categories can help distinguish compute-intensive, memory-intensive, and balanced utilization patterns.

Classification confidence and data sufficiency depend on the available historical information.

## 📸 Screenshots

### Overview Dashboard
![CloudMind Overview](screenshots/Screenshot 2026-12-25 135149.png)

### Monitoring
![Monitoring](docs/screenshots/monitoring.png)

### AI Cloud Advisor
![AI Cloud Advisor](screenshots/Screenshot 2026-12-25 135203.png)

### AI Overview
![AI Overview](screenshots/Screenshot 2026-12-25 135229.png)

### 6. Anomaly Detection

Identifies unusual patterns in resource utilization.

The anomaly detection component uses machine learning to analyze resource behavior and identify observations that differ from expected patterns.

This helps highlight resources that may require further investigation.

An anomaly is an indication for investigation, not proof of an infrastructure failure.

### 7. Root Cause Analysis

Uses Generative AI to investigate a selected incident.

It analyzes relevant resource and incident information to produce:

- A description of the observed issue.
- Possible contributing factors.
- An explanation of the resource behavior.
- Suggested investigation steps.
- Potential corrective recommendations.

The analysis is AI-generated and should be treated as an investigative aid, not a definitive diagnosis.

### 8. AI Cloud Advisor

Provides a natural-language interface for cloud-related questions.

Users can ask questions about resource utilization, optimization, infrastructure behavior, and monitoring insights.

The advisor uses the configured Groq language model to generate contextual responses.

Example questions:

- Why might a VM have high CPU utilization?
- What does resource over-provisioning mean?
- How can I improve infrastructure efficiency?
- What should I investigate when memory utilization increases?
- Explain the optimization opportunities in my environment.

### 9. Cost Intelligence

Provides estimated infrastructure cost insights.

It combines resource information and illustrative pricing assumptions to identify potential cost optimization opportunities.

Users can explore estimated resource costs and possible savings.

**Important:** These are illustrative estimates, not actual AWS billing records. The project does not currently retrieve real cloud invoices or billing data.

### 10. AI Overview

Combines AI-generated insights from different CloudMind capabilities into a unified summary.

It provides a higher-level understanding of:

- Infrastructure observations.
- Resource optimization opportunities.
- Workload intelligence.
- Cost-related insights.
- Potential issues requiring attention.

This section helps users interpret multiple analytical results together.

---

## 🧠 AI Capabilities

CloudMind integrates machine learning and Generative AI for different analytical tasks.

### 1. AI Cloud Advisor

A conversational cloud assistant powered by Groq.

It accepts natural-language questions and generates cloud-related explanations and recommendations.

### 2. AI Root Cause Analysis

Uses selected incident information and relevant evidence to generate a contextual investigation.

Rather than simply reporting an anomaly, it attempts to explain what might have contributed to the observed behavior.

### 3. Workload Intelligence

Uses trained machine learning components to identify workload characteristics based on resource utilization.

### 4. AI Cost Intelligence

Uses AI to interpret cost-related optimization information and communicate potential opportunities in an understandable way.

### 5. Unified AI Orchestrator

Coordinates information from multiple analytical components.

It brings together:

- Simulated resource information.
- Historical utilization records.
- Resource optimization results.
- Cost optimization insights.
- Workload classifications.
- Anomaly information.
- Forecasting information.

The goal is to provide a more complete picture instead of requiring users to interpret every analytical module independently.

---

## 🏗️ System Architecture

CloudMind follows a modular full-stack architecture.

```text
                 USER
                   |
                   v
       +-----------------------+
       |   CloudMind Dashboard |
       | HTML / CSS / JS       |
       | Bootstrap / Chart.js  |
       +-----------------------+
                   |
                   v
       +-----------------------+
       |     FastAPI Backend   |
       | REST API              |
       +-----------------------+
                   |
        +----------+----------+
        |          |          |
        v          v          v
   Resource    Analytics    AI Services
   Simulator   & ML         Groq API
        |          |          |
        |     +----+----+     |
        |     |         |     |
        |     v         v     v
        |  Anomaly  Forecast  AI Advisor
        |  Detection        RCA / Cost AI
        |     |
        |     v
        |  Workload Intelligence
        |
        +----------+----------+
                   |
                   v
          +----------------+
          |    Supabase    |
          | Persistence &  |
          | Historical Data|
          +----------------+

       Local Development Environment
                   |
                   v
             +-----------+
             | LocalStack|
             | AWS-like  |
             | Simulation|
             +-----------+
```

### Architecture explanation

**Frontend**

The frontend provides the dashboard, visualizations, navigation, and user interactions.

It communicates with the backend through REST API requests.

**Backend**

FastAPI handles API requests, resource information, optimization logic, machine learning operations, and AI service integration.

**Database**

Supabase provides persistent storage for historical resource and related application data.

**Machine Learning**

Scikit-learn and other Python libraries support resource analysis, anomaly detection, workload intelligence, and forecasting.

**Generative AI**

Groq provides hosted language model inference for AI-powered cloud assistance and analysis.

**LocalStack**

LocalStack provides an AWS-compatible environment for local experimentation with AWS-style services through Boto3.

It is not a real AWS account or production cloud infrastructure.

---

## 🛠️ Technology Stack

### Backend

| Technology | Purpose |
|---|---|
| Python | Core backend and analytical logic |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| Boto3 | AWS SDK interface for LocalStack experimentation |
| Python-dotenv | Environment variable management |

### Frontend

| Technology | Purpose |
|---|---|
| HTML5 | Dashboard structure |
| CSS3 | Styling and responsive layout |
| JavaScript (ES6) | Frontend functionality and API integration |
| Bootstrap 5.3.3 | UI components and responsive layout |
| Chart.js | Data visualization |
| Google Fonts – Inter | Typography |

### AI and Machine Learning

| Technology | Purpose |
|---|---|
| Groq API | Hosted Generative AI inference |
| Scikit-learn | Machine learning algorithms |
| NumPy | Numerical computation |
| Pandas | Data manipulation and analysis |
| SciPy | Scientific computing |
| Joblib | Saving and loading trained models |

### Database and Infrastructure

| Technology | Purpose |
|---|---|
| Supabase | Database and historical data persistence |
| LocalStack | Local AWS-compatible development environment |
| Render | Backend and frontend hosting |
| Git & GitHub | Version control and source code hosting |

---

## ☁️ Infrastructure and Simulation

This is one of the most important aspects of CloudMind.

CloudMind is designed to demonstrate cloud monitoring and optimization concepts without requiring real cloud infrastructure.

### 1. Simulated Virtual Machines

The project includes ten simulated virtual machines.

These virtual machines provide resource information and CPU, memory, and disk utilization values for monitoring and analytical operations.

They are application-generated resources, not actual EC2 instances.

### 2. LocalStack Integration

LocalStack is used during local development to experiment with AWS-compatible infrastructure functionality.

The backend uses Boto3 to communicate with AWS-style services through the LocalStack environment.

This provides a way to develop and test AWS-oriented integration logic without connecting to a real AWS account.

### 3. Supabase Persistence

Supabase stores historical resource and application information.

Historical records can be used by analytical components to examine past resource behavior and generate optimization insights.

### 4. Render Deployment

The public CloudMind deployment runs on Render's free web service.

LocalStack is not hosted as part of the Render deployment.

Consequently:

- Simulated resource monitoring and supported analytical features can operate on the deployed application.
- Historical data can be retrieved from Supabase.
- Live LocalStack resources are not available on the hosted instance.
- AWS-related endpoints that require a reachable LocalStack service may be unavailable.
- The unified optimization flow handles LocalStack connection failures and can continue using available simulator and historical information.

### 5. Cost Estimation

CloudMind uses illustrative pricing assumptions to demonstrate cost analysis.

It does not connect to AWS Cost Explorer, Azure Cost Management, or Google Cloud Billing.

**In short:** CloudMind demonstrates cloud intelligence concepts using simulated infrastructure, LocalStack-based development, stored historical data, machine learning, and Generative AI—not real cloud-provider monitoring.

---

## 🖥️ How to Use CloudMind

### Step 1: Open the dashboard

Open the deployed CloudMind application in your browser.

The Overview page provides the initial summary of the environment.

### Step 2: Explore cloud resources

Navigate to **Cloud Resources** to inspect the simulated virtual machines and their utilization.

### Step 3: Monitor resource utilization

Open **Monitoring** to explore CPU, memory, and disk utilization.

### Step 4: Analyze optimization opportunities

Navigate to **Optimization Center** to inspect resource optimization recommendations.

### Step 5: Explore workload intelligence

Open **Workload Intelligence** to examine workload classifications and resource behavior.

### Step 6: Investigate anomalies

Navigate to **Anomaly Detection** to inspect unusual resource utilization patterns.

### Step 7: Investigate incidents with AI

Open **Root Cause Analysis** and select an available incident to generate an AI-assisted investigation.

### Step 8: Ask the AI Cloud Advisor

Navigate to **AI Cloud Advisor** and submit a natural-language question about cloud resources or optimization.

### Step 9: Explore cost insights

Open **Cost Intelligence** to understand estimated costs and possible savings opportunities.

### Step 10: Review unified insights

Navigate to **AI Overview** to explore the combined AI-generated insights.

---

## ⚙️ Installation and Local Setup

Follow these instructions to run CloudMind locally.

### Prerequisites

- Python 3.10 or a compatible version for the pinned dependencies.
- Git.
- A Supabase account.
- A Groq API key.
- LocalStack is optional and required only for local AWS-compatible functionality.

### 1. Clone the repository

```bash
git clone https://github.com/Sakshamup/CloudMind.git
cd CloudMind
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use Command Prompt instead:

```cmd
venv\Scripts\activate.bat
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Add the required configuration:

```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_api_key

GROQ_API_KEY=your_groq_api_key
CLOUDMIND_GROQ_MODEL=openai/gpt-oss-20b
```

Replace the placeholder values with your own credentials.

Do not commit `.env` to GitHub.

### 5. Run the application

```bash
python -m uvicorn main:app --reload
```

### 6. Open CloudMind

Dashboard:

```text
http://127.0.0.1:8000/
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

---

## 🔐 Environment Variables

| Variable | Required | Description |
|---|---|---|
| `SUPABASE_URL` | Yes | Supabase project URL |
| `SUPABASE_KEY` | Yes | Supabase API key used by the backend |
| `GROQ_API_KEY` | Yes for AI functionality | Groq API key |
| `CLOUDMIND_GROQ_MODEL` | Optional | Groq model identifier; defaults to `openai/gpt-oss-20b` |

Keep all credentials private. Never publish API keys in source code, screenshots, or public repositories.

---

## 🔌 API Documentation

CloudMind exposes REST API endpoints through FastAPI.

The interactive API documentation is available at:

```text
/docs
```

### General

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api` | General API information |
| GET | `/health` | Application health check |

### Resource Monitoring

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/resources` | Retrieve simulated resources |
| GET | `/api/dashboard` | Retrieve dashboard information |
| GET | `/api/history?limit=100` | Retrieve resource history |

### Optimization

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/optimization` | Resource optimization |
| GET | `/api/optimization/historical` | Historical optimization analysis |
| GET | `/api/optimization/unified` | Unified optimization insights |
| GET | `/api/cost-optimization` | Cost optimization analysis |

### Monitoring and Analytics

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/anomalies` | Detect resource anomalies |
| GET | `/api/forecasting` | CPU utilization forecasting |
| GET | `/api/workload-intelligence/{vm_id}` | Workload analysis for a VM |

### AWS-Compatible / LocalStack

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/aws/resources` | Retrieve LocalStack resources |
| GET | `/api/aws/monitoring` | AWS-compatible monitoring |
| GET | `/api/aws/history?limit=1000` | Retrieve stored AWS-related history |
| GET | `/api/aws/historical-optimization` | Historical AWS-related optimization |
| GET | `/api/aws/optimization` | AWS-compatible optimization |

**Note:** AWS endpoints that require a live LocalStack connection are intended for local development. Their availability is not guaranteed on the Render deployment.

### AI Services

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/ai/overview` | Combined AI insights |
| GET | `/api/ai/cost-intelligence` | AI cost analysis |
| GET | `/api/ai/cost-report` | AI-generated cost report |
| GET | `/api/ai/root-cause` | Root cause analysis information |
| POST | `/api/ai/advisor` | Submit a question to the AI Cloud Advisor |

For exact request and response schemas, use the interactive Swagger documentation at `/docs`.

---

## 🤖 Machine Learning Components

CloudMind combines multiple analytical approaches.

### Anomaly Detection

Machine learning is used to identify unusual resource utilization behavior.

The output highlights observations that may require further investigation.

### CPU Forecasting

The forecasting component generates short-term CPU utilization predictions, targeting a 15-minute forecast horizon.

Forecast availability depends on sufficient historical data and the availability of the trained model.

### Workload Classification

Trained machine learning components analyze resource utilization patterns and classify workload characteristics.

The classification output helps interpret whether a workload is more compute-oriented, memory-oriented, or balanced.

### Historical Optimization

Historical resource information is analyzed to identify utilization patterns and potential resource allocation improvements.

### Cost Optimization

Illustrative pricing assumptions are combined with resource utilization analysis to estimate cost-related optimization opportunities.

**Model availability note:** Forecasting and workload analysis can report insufficient history or unavailable predictions when the available resource data does not meet their requirements. These are expected data limitations, not necessarily application failures.

---

## 🌐 Deployment

CloudMind is deployed using **Render**.

The deployment uses a single FastAPI web service to serve both the backend APIs and frontend dashboard.

### Render configuration

| Setting | Value |
|---|---|
| Runtime | Python 3 |
| Branch | `main` |
| Build command | `pip install -r requirements.txt` |
| Start command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Health check | `/health` |
| Instance | Free |

The following environment variables are configured in the Render dashboard:

- `SUPABASE_URL`
- `SUPABASE_KEY`
- `GROQ_API_KEY`
- `CLOUDMIND_GROQ_MODEL`

### Free-tier considerations

The hosted application uses Render's free instance.

As a result:

- The service may sleep after inactivity.
- The first request after sleeping may take longer while the service wakes up.
- Available memory and compute resources are limited.
- External services such as Supabase and Groq remain subject to their respective quotas and availability.

---

## 🔮 Limitations and Future Improvements

CloudMind is an evolving portfolio project. Potential future improvements include:

- More advanced forecasting and anomaly detection.
- Improved workload classification with additional historical data.
- More detailed resource-level analytics.
- Better AI-generated explanations and recommendation evaluation.
- Improved monitoring and error reporting.
- More comprehensive testing and observability.
- Optional authentication and API access controls.
- Improved historical trend visualization.

Real AWS, Azure, and Google Cloud integrations are not currently implemented. The current project intentionally focuses on simulated infrastructure and LocalStack-based experimentation.

---

## 📁 Project Structure

```text
CloudMind/
│
├── ai_services/
│   └── AI-related backend services
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── js/
│       ├── app.js
│       ├── router.js
│       ├── state.js
│       ├── api.js
│       ├── components.js
│       └── pages/
│           ├── overview.js
│           ├── resources.js
│           ├── monitoring.js
│           ├── optimization.js
│           ├── workload.js
│           ├── anomalies.js
│           ├── rca.js
│           ├── advisor.js
│           ├── cost.js
│           └── aiOverview.js
│
├── models/
│   └── Trained machine learning model files
│
├── datasets/
│   └── Development and historical datasets
│
├── scripts/
│   └── Supporting scripts
│
├── tests/
│   └── Test files
│
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*This is a high-level representation of the repository. Individual supporting files and modules may evolve as the project develops.*

---

## ⚠️ Disclaimer

CloudMind is an educational, experimental, and portfolio-oriented project intended to demonstrate the application of cloud computing concepts, machine learning, and Generative AI in infrastructure monitoring and optimization.

It is not a production cloud management platform.

All simulated virtual machine metrics and illustrative cost estimates should be interpreted as demonstration data. LocalStack is used for AWS-compatible local experimentation and should not be confused with actual AWS infrastructure.

AI-generated insights and optimization recommendations may be inaccurate or incomplete. They should be independently evaluated before being used in real infrastructure environments.

---

## 👨‍💻 Author

**Saksham Upadhyay**

Engineering Graduate | AI & Machine Learning | Generative AI | Cloud Computing | Software Development

- GitHub: [@Sakshamup](https://github.com/Sakshamup)
- Project Repository: [CloudMind](https://github.com/Sakshamup/CloudMind)

---

**If you find CloudMind interesting, consider giving the repository a ⭐ on GitHub!**

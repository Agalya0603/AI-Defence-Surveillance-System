# AI-Powered Autonomous Defence Surveillance and Soldier Assistance System

## Project Overview

An AI-powered academic research prototype demonstrating reliability-aware data fusion, self-adaptive multi-agent analysis, causal reasoning, knowledge graph construction, and digital twin simulation.

The platform integrates synthetic soldier and drone telemetry with contextual environmental data for evidence-based analysis and human-reviewed decision support.

**Research Scope:** This project is strictly for academic research and simulation. It does not monitor real soldiers, control physical defence equipment, or perform automated real-world actions.

## Key Features

- Reliability-aware data fusion
- Machine learning-based anomaly detection
- LangGraph-based multi-agent workflow
- Causal reasoning and counterfactual simulation
- NetworkX knowledge graph
- Digital twin visualization
- Evidence-based decision intelligence
- ADMIN and REVIEWER role management
- JWT authentication
- Offline event synchronization
- Live synthetic telemetry simulation
- Audit logging

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend API | FastAPI |
| Dashboard | Streamlit |
| Multi-Agent Workflow | LangGraph |
| Machine Learning | Scikit-learn |
| Causal Analysis | DoWhy |
| Knowledge Graph | NetworkX |
| Database | SQLite |
| Visualization | Plotly, Folium |
| Generative AI | Google Gemini API |
| Authentication | JWT, bcrypt |
| Development Environment | Visual Studio Code |


## Project Architecture
- agents/ - Multi-agent AI workflow
- anomaly_detection/ - Anomaly detection
- auth/ - Authentication and role management
- causal_ai/ - Causal reasoning
- dashboard/ - Streamlit dashboard
- data_collection/ - Data collection and simulation
- data_fusion/ - Data integration and reliability
- database/ - SQLite and human review
- decision_intelligence/ - Evidence and AI explanations
- digital_twin/ - Digital twin visualization
- knowledge_graph/ - Knowledge graph
- offline/ - Offline synchronization
- pwa/ - Progressive Web App
- simulation/ - Counterfactual simulation
- tests/ - Automated tests

## Prerequisites
- Python 3.11 or later
- pip
- Visual Studio Code
- Git

## Installation

1. Clone the repository:
   `git clone https://github.com/Agalya0603/AI-Defence-Surveillance-System.git`
2. Navigate to the project directory:
   `cd AI-Defence-Surveillance-System`
3. Create a virtual environment:
   `python -m venv venv`
4. Activate the environment:
   `.\venv\Scripts\Activate.ps1`
5. Install dependencies:
   `pip install -r requirements.txt`

## Environment Configuration
Copy `.env.example` to `.env` and configure the required API keys and JWT secret locally.
Never commit `.env` or expose credentials publicly.

## Running the Application

### 1. Start FastAPI Backend
Open a terminal and run:
```powershell
uvicorn main:app --host 127.0.0.1 --port 8000
```
API Documentation: http://127.0.0.1:8000/docs

### 2. Start Streamlit Dashboard
Open another terminal and run:
```powershell
streamlit run dashboard/app.py --server.port 8501
```
Dashboard: http://localhost:8501

### 3. Run Live Simulation
```powershell
python -m data_collection.live_simulation_engine --interval 2 --cycles 3
```

## Running Tests
Run the automated tests using:
```powershell
python -m pytest tests/ -v
```

## Research Scope and Limitations
This project is an academic software research prototype developed for simulation, analysis, visualization, and human-reviewed decision support.
It uses synthetic soldier and drone telemetry along with contextual environmental data.
External data availability depends on configured sources and API access.
AI-generated explanations may require human verification.
The system is not intended for operational military deployment or autonomous real-world decision-making.

## Security
- Keep API keys and JWT secrets in the local `.env` file.
- Do not commit credentials, database files, or private tokens.
- Use role-based authorization for protected operations.

## Author
Developed as an MCA academic research project.

## License
Add an appropriate open-source license before publicly distributing this project.


## Architecture Diagram

```mermaid
flowchart TD
    A["Data Sources<br/>Synthetic Soldier and Drone Telemetry<br/>Open-Meteo and NASA FIRMS"]
    B["Reliability-Aware Data Fusion"]
    C["AI Analysis<br/>Anomaly Detection<br/>LangGraph Multi-Agent Workflow"]
    D["Intelligence Layer<br/>Causal Reasoning<br/>Knowledge Graph<br/>Evidence Analysis"]
    E["Digital Twin<br/>Counterfactual Simulation"]
    F["Application Layer<br/>FastAPI | Streamlit | PWA"]
    G["Human Review<br/>ADMIN and REVIEWER"]
    H["Audit Logging"]

    A --> B --> C --> D --> E --> F
    F --> G --> H
```

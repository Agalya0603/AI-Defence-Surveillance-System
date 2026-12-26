import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import httpx
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from database.human_review import (
    get_pending_reviews,
    get_review_history,
    submit_human_review
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

FILES = {
    "evidence": PROJECT_ROOT / "decision_intelligence" / "evidence_report.json",
    "gemini": PROJECT_ROOT / "decision_intelligence" / "gemini_explanation.json",
    "anomaly": PROJECT_ROOT / "anomaly_detection" / "anomaly_results.json",
    "fused": PROJECT_ROOT / "data_fusion" / "fused_data.json",
    "map": PROJECT_ROOT / "digital_twin" / "digital_twin_map.html",
    "counterfactual": PROJECT_ROOT / "digital_twin" / "counterfactual_comparison.html"
}


def load_json(path):
    if not path.exists():
        return None

    try:
        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return None


def load_live_telemetry(limit=100):
    """Read recent synthetic telemetry records from SQLite."""

    database_path = PROJECT_ROOT / "database" / "defence_surveillance.db"
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row

    try:
        rows = connection.execute(
            """
            SELECT id, record_data, collection_time
            FROM data_records
            WHERE source_name = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            ("LIVE_SIMULATION", limit)
        ).fetchall()

        records = []

        for row in rows:
            record = json.loads(row["record_data"])
            record["database_id"] = row["id"]
            records.append(record)

        return records

    except (sqlite3.Error, json.JSONDecodeError) as error:
        st.error(f"Telemetry database error: {error}")
        return []

    finally:
        connection.close()


def load_admin_audit_logs(access_token, limit=200):
    """Retrieve audit records from the protected FastAPI endpoint."""

    try:
        response = httpx.get(
            f"{API_BASE_URL}/admin/audit-logs",
            headers={"Authorization": f"Bearer {access_token}"},
            params={"limit": limit},
            timeout=15
        )

        if response.status_code == 200:
            return response.json(), None

        return None, response.status_code

    except httpx.RequestError:
        return None, "CONNECTION_ERROR"


def show_html(path, height=600):
    if path.exists():
        html = path.read_text(encoding="utf-8")
        components.html(html, height=height, scrolling=True)
    else:
        st.warning(f"File not available: {path.name}")


st.set_page_config(
    page_title="AI Defence Surveillance Dashboard",
    page_icon="🛰️",
    layout="wide"
)




# PREMIUM DEFENCE THEME
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071426 0%, #0b1d32 55%, #102840 100%);
    color: #e8eef5;
}
header[data-testid="stHeader"] {
    background: rgba(7, 20, 38, 0.95);
}
section[data-testid="stSidebar"] {
    background: #09182a;
    border-right: 1px solid #263b52;
}
section[data-testid="stSidebar"] * {
    color: #e8eef5;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
h1, h2, h3 {
    color: #f0c66b !important;
    font-weight: 700 !important;
}
p, label, .stMarkdown {
    color: #d5dfeb;
}
div[data-testid="stMetric"] {
    background: #102943;
    border: 1px solid #29445e;
    border-radius: 12px;
    padding: 18px;
}
div[data-testid="stMetricValue"] {
    color: #f0c66b;
}
.stTextInput input {
    background: #102943;
    color: white;
    border: 1px solid #48617a;
    border-radius: 8px;
}
.stButton button, .stFormSubmitButton button {
    background: linear-gradient(90deg, #b88b37, #e2bd69);
    color: #071426;
    border: none;
    border-radius: 8px;
    font-weight: 700;
    padding: 0.55rem 1.2rem;
}
.stButton button:hover, .stFormSubmitButton button:hover {
    border: 1px solid #f4d58c;
    color: #071426;
}
div[data-testid="stForm"] {
    background: #10243a;
    border: 1px solid #304962;
    border-radius: 14px;
    padding: 24px;
}
hr {
    border-color: #304962;
}
</style>
""", unsafe_allow_html=True)

# AUTHENTICATION
API_BASE_URL = "http://127.0.0.1:8000"

if "access_token" not in st.session_state:
    st.session_state["access_token"] = None

if "current_user" not in st.session_state:
    st.session_state["current_user"] = None

token = st.session_state.get("access_token")
current_user = None

if token:
    try:
        response = httpx.get(
            f"{API_BASE_URL}/auth/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )

        if response.status_code == 200:
            current_user = response.json()
            st.session_state["current_user"] = current_user
        else:
            st.session_state["access_token"] = None
            st.session_state["current_user"] = None

    except httpx.RequestError:
        st.error("Unable to connect to FastAPI server. Please start the backend.")
        st.stop()


if not st.session_state.get("access_token"):

    left, right = st.columns([1.25, 0.85], gap="large")

    with left:
        st.markdown("""
        <div style="padding:35px 15px 20px 5px;">
            <div style="color:#e5bd68; font-size:14px;
                        letter-spacing:4px; font-weight:700;">
                DEFENCE INTELLIGENCE PLATFORM
            </div>
            <h1 style="font-size:42px; line-height:1.2;
                       color:#f2c96d !important; margin-top:22px;">
                AI-POWERED<br>DEFENCE SURVEILLANCE
            </h1>
            <h3 style="color:#d9e5f0 !important;
                       font-size:22px; font-weight:400;">
                & Soldier Assistance System
            </h3>
            <p style="font-size:16px; color:#b9c9d9;
                      line-height:1.8; margin-top:22px;">
                An intelligent research platform for reliability-aware
                data fusion, multi-agent analysis, causal reasoning
                and digital twin simulation.
            </p>
            <hr style="border:1px solid #304962; margin:30px 0;">
            <div style="background:#102943; padding:17px;
                        border-radius:10px; margin-bottom:12px;">
                <b style="color:#f0c66b;">01 | MULTI-AGENT AI</b><br>
                <span style="color:#d5dfeb;">Adaptive analytical workflow</span>
            </div>
            <div style="background:#102943; padding:17px;
                        border-radius:10px; margin-bottom:12px;">
                <b style="color:#f0c66b;">02 | CAUSAL INTELLIGENCE</b><br>
                <span style="color:#d5dfeb;">Evidence-based reasoning and analysis</span>
            </div>
            <div style="background:#102943; padding:17px;
                        border-radius:10px;">
                <b style="color:#f0c66b;">03 | DIGITAL TWIN</b><br>
                <span style="color:#d5dfeb;">Simulation and scenario visualization</span>
            </div>
            <p style="color:#8296aa; font-size:12px; margin-top:30px;">
                ACADEMIC RESEARCH PROTOTYPE | SIMULATION ONLY
            </p>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div style="padding:20px 5px 5px 5px;">
            <p style="color:#e5bd68; letter-spacing:3px;
                      font-size:12px; font-weight:700;">
                SECURE ACCESS
            </p>
            <h2 style="color:#f2c96d !important;
                       font-size:30px;">
                Welcome Back
            </h2>
            <p style="color:#b9c9d9;">
                Sign in to access the intelligence dashboard.
            </p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter password"
            )
            login_submitted = st.form_submit_button(
                "SECURE LOGIN",
                use_container_width=True
            )

            if login_submitted:
                try:
                    response = httpx.post(
                        f"{API_BASE_URL}/auth/login",
                        json={
                            "username": username,
                            "password": password
                        },
                        timeout=10
                    )

                    if response.status_code == 200:
                        login_data = response.json()
                        st.session_state["access_token"] = login_data["access_token"]
                        st.success("Login successful.")
                        st.rerun()
                    else:
                        st.error("Invalid username or password, or account inactive.")

                except httpx.RequestError:
                    st.error("Unable to connect to FastAPI server.")

        st.caption("Protected access | Role-based authentication")

    st.stop()

current_user = st.session_state["current_user"]


st.title("AI Defence Surveillance & Soldier Assistance System")

st.caption(
    "Reliability-Aware Multi-Agent AI | Causal Reasoning | "
    "Knowledge Graph | Digital Twin"
)

st.info(
    "Demonstration environment: soldier and drone telemetry are synthetic. "
    "This dashboard provides analytical decision support only."
)

evidence = load_json(FILES["evidence"]) or {}
gemini = load_json(FILES["gemini"]) or {}
anomaly = load_json(FILES["anomaly"]) or {}
fused = load_json(FILES["fused"]) or {}

st.sidebar.title("System Navigation")
st.sidebar.write(f"User: {current_user['username']}")
st.sidebar.write(f"Role: {current_user['role']}")

if st.sidebar.button("Logout"):
    st.session_state["access_token"] = None
    st.session_state["current_user"] = None
    st.rerun()


available_pages = [
    "Overview",
    "Data Sources",
    "Anomaly Analysis",
    "Gemini Explanation",
    "Digital Twin",
    "Counterfactual Analysis",
    "Human Review",
    "Live Monitoring"
]

if current_user["role"] == "ADMIN":
    available_pages.append("Admin Audit Logs")

page = st.sidebar.radio(
    "Select Module",
    available_pages
)

st.sidebar.divider()
st.sidebar.caption("AI Decision Support - Simulation Only")



# OVERVIEW
if page == "Overview":

    st.markdown("""
    <div style="padding:24px 26px; background:linear-gradient(110deg,#102943,#173956);
                border:1px solid #36536d; border-radius:14px; margin-bottom:22px;">
        <div style="color:#e5bd68; font-size:12px; letter-spacing:3px;
                    font-weight:700;">DEFENCE INTELLIGENCE | RESEARCH PLATFORM</div>
        <h1 style="color:#f2c96d !important; font-size:32px; margin:12px 0 5px;">
            COMMAND CENTRE
        </h1>
        <div style="color:#d5dfeb; font-size:15px;">
            Integrated Surveillance Analytics & Soldier Assistance
        </div>
        <div style="color:#9fb3c7; font-size:12px; margin-top:12px;">
            ACADEMIC RESEARCH PROTOTYPE ? SIMULATION ENVIRONMENT
        </div>
    </div>
    """, unsafe_allow_html=True)

    results = anomaly.get("results", [])

    unusual_count = sum(
        1 for item in results
        if item.get("analysis_status") == "UNUSUAL_PATTERN"
    )

    reports = evidence.get("reliability_reports", [])

    st.markdown("### INTELLIGENCE SUMMARY")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("DATA SOURCES", len(reports))
    col2.metric("ENTITIES ANALYSED", len(results))
    col3.metric("UNUSUAL PATTERNS", unusual_count)
    col4.metric(
        "GEMINI STATUS",
        gemini.get("status", "NOT AVAILABLE")
    )

    st.markdown("---")
    st.markdown("### INTELLIGENCE MODULES")

    module_data = [
        ("01", "Data Collection", "Environmental and simulated telemetry"),
        ("02", "Reliability-Aware Data Fusion", "Source quality and evidence integration"),
        ("03", "Anomaly Detection", "Unusual pattern analysis"),
        ("04", "Multi-Agent AI", "LangGraph analytical coordination"),
        ("05", "Causal Reasoning", "Possible contributing factor analysis"),
        ("06", "Knowledge Graph", "Entity and evidence relationships"),
        ("07", "Counterfactual Simulation", "Alternative scenario comparison"),
        ("08", "Decision Intelligence", "Evidence, confidence and uncertainty"),
        ("09", "Gemini Explanation", "AI-generated explanation support"),
        ("10", "Digital Twin", "Virtual environment visualization")
    ]

    for row_start in range(0, len(module_data), 2):
        columns = st.columns(2)

        for column, item in zip(
            columns,
            module_data[row_start:row_start + 2]
        ):
            number, name, description = item

            column.markdown(f"""
            <div style="background:#102943; border:1px solid #304c65;
                        border-radius:11px; padding:17px; margin-bottom:12px;
                        min-height:112px;">
                <div style="color:#e5bd68; font-size:12px;
                            letter-spacing:2px;">MODULE {number}</div>
                <div style="color:#f0c66b; font-size:16px;
                            font-weight:700; margin:8px 0;">{name}</div>
                <div style="color:#bdccda; font-size:13px;">{description}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### HUMAN-IN-THE-LOOP REVIEW")

    st.info(
        "AI-generated analysis is provided only as decision support. "
        "Human verification is required. No automated real-world action "
        "is performed."
    )

    st.caption(
        "All soldier and drone telemetry used in this research prototype "
        "is simulated. Public environmental observations are contextual data."
    )


# DATA SOURCES
elif page == "Data Sources":

    st.header("Data Source Monitoring")

    reports = evidence.get("reliability_reports", [])

    if reports:
        st.dataframe(pd.DataFrame(reports), use_container_width=True)
    else:
        st.warning("Reliability reports are not available.")

    st.subheader("Collected Environmental Data")

    weather = fused.get("data_sources", {}).get("weather", {})

    if weather:
        c1, c2, c3 = st.columns(3)

        c1.metric("Temperature", f"{weather.get('temperature_c', 'N/A')} °C")
        c2.metric("Humidity", f"{weather.get('humidity_percent', 'N/A')} %")
        c3.metric("Wind Speed", f"{weather.get('wind_speed_kmh', 'N/A')} km/h")

    nasa_records = fused.get("data_sources", {}).get("nasa_satellite", [])

    st.write("NASA FIRMS observations:", len(nasa_records))

    if not nasa_records:
        st.info("No satellite observations were returned for the queried area.")


# ANOMALY ANALYSIS
elif page == "Anomaly Analysis":

    st.header("Synthetic Telemetry Anomaly Analysis")

    results = anomaly.get("results", [])

    if results:
        st.dataframe(pd.DataFrame(results), use_container_width=True)

        for item in results:
            st.write(
                f"**{item.get('entity_id')}** — "
                f"{item.get('analysis_status')}"
            )
            st.write("Anomaly Score:", item.get("anomaly_score"))
    else:
        st.warning("Anomaly results are not available.")

    st.caption(
        "An unusual statistical pattern is not proof of suspicious activity."
    )


# GEMINI EXPLANATION
elif page == "Gemini Explanation":

    st.header("Gemini AI Evidence Explanation")

    if gemini.get("status") == "SUCCESS":

        st.success("Gemini explanation generated successfully.")

        st.write("Model:", gemini.get("model"))
        st.write("Generated at:", gemini.get("generated_at"))

        st.markdown(gemini.get("explanation", "No explanation available."))

    else:
        st.warning(
            "Gemini explanation is not available. "
            "Run the Gemini explanation module first."
        )


# DIGITAL TWIN
elif page == "Digital Twin":

    st.header("Interactive Digital Twin")

    show_html(FILES["map"], height=650)

    st.caption(
        "Soldier telemetry is synthetic. Drone location is illustrative."
    )


# COUNTERFACTUAL ANALYSIS
elif page == "Counterfactual Analysis":

    st.header("Counterfactual What-If Scenario Comparison")

    simulation_file = (
        PROJECT_ROOT / "simulation" / "counterfactual_results.json"
    )

    simulation = load_json(simulation_file) or {}

    scenarios = simulation.get("scenarios", {})
    comparison = simulation.get("comparison", {})

    if scenarios:

        a = scenarios.get("scenario_a", {})
        b = scenarios.get("scenario_b", {})

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Scenario A",
            a.get("mean_telemetry_deviation", "N/A")
        )

        col2.metric(
            "Scenario B",
            b.get("mean_telemetry_deviation", "N/A")
        )

        col3.metric(
            "Mean Difference",
            comparison.get("mean_difference", "N/A")
        )

        show_html(FILES["counterfactual"], height=500)

        st.subheader("Scenario Details")
        st.json(scenarios)

        st.info(
            "These results compare synthetic scenarios under an assumed "
            "mathematical model. They do not establish actual causation "
            "or predict real-world outcomes."
        )

    else:
        st.warning("Counterfactual results are not available.")


# HUMAN REVIEW
elif page == "Human Review":

    st.header("Human Review and Verification")

    st.warning(
        "Review the statistical anomaly evidence carefully. "
        "An unusual pattern alone does not establish a real-world threat."
    )

    try:
        records = get_pending_reviews()
        history = get_review_history()

        if records:

            st.subheader("Available Anomaly Records")

            display_records = [
                {
                    "Anomaly ID": item["id"],
                    "Entity": item["entity_id"],
                    "Analysis Status": item["analysis_status"],
                    "Anomaly Score": item["anomaly_score"]
                }
                for item in records
            ]

            st.dataframe(
                pd.DataFrame(display_records),
                use_container_width=True
            )

            st.subheader("Submit Human Review")

            record_options = {
                f"{item['entity_id']} | ID: {item['id']}": item["id"]
                for item in records
            }

            with st.form("human_review_form"):

                selected_record = st.selectbox(
                    "Select Anomaly Record",
                    list(record_options.keys())
                )

                reviewer_name = st.text_input(
                    "Reviewer Name",
                    value=current_user["username"],
                    disabled=True
                )

                review_status = st.selectbox(
                    "Review Decision",
                    ["APPROVED", "REJECTED"]
                )

                review_comments = st.text_area(
                    "Review Comments",
                    placeholder="Enter your review observations..."
                )

                submitted = st.form_submit_button("Submit Review")

                if submitted:

                    if not reviewer_name.strip():
                        st.error("Please enter the reviewer name.")

                    else:
                        try:
                            review_id = submit_human_review(
                                anomaly_event_id=record_options[selected_record],
                                reviewer_name=reviewer_name,
                                review_status=review_status,
                                review_comments=review_comments
                            )

                            st.success(
                                f"Review submitted successfully. "
                                f"Review ID: {review_id}"
                            )

                            st.rerun()

                        except (ValueError, Exception) as error:
                            st.error(f"Unable to save review: {error}")

        else:
            st.info("No anomaly records are available for review.")

        st.divider()

        st.subheader("Human Review History")

        if history:
            st.dataframe(
                pd.DataFrame(history),
                use_container_width=True
            )
        else:
            st.info("No human reviews have been submitted yet.")

    except Exception as error:
        st.error(f"Human Review module error: {error}")



# LIVE MONITORING
elif page == "Live Monitoring":

    st.header("Live Soldier and Drone Monitoring")

    st.caption(
        "Latest synthetic telemetry records retrieved from SQLite. "
        "Research simulation only."
    )

    if st.button("Refresh Telemetry"):
        st.rerun()

    telemetry = load_live_telemetry(limit=100)

    if telemetry:

        latest_by_entity = {}

        for record in telemetry:
            entity_id = record.get("entity_id")
            if entity_id and entity_id not in latest_by_entity:
                latest_by_entity[entity_id] = record

        latest_records = list(latest_by_entity.values())

        soldiers = [
            item for item in latest_records
            if item.get("entity_type") == "SOLDIER"
        ]

        drones = [
            item for item in latest_records
            if item.get("entity_type") == "DRONE"
        ]

        st.subheader("Monitoring Summary")

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Entities", len(latest_records))
        col2.metric("Soldiers", len(soldiers))
        col3.metric("Drones", len(drones))

        st.divider()
        st.subheader("Entity Status")

        display_records = []

        for item in latest_records:
            display_records.append({
                "Entity ID": item.get("entity_id"),
                "Type": item.get("entity_type"),
                "Latitude": item.get("latitude"),
                "Longitude": item.get("longitude"),
                "Battery (%)": item.get("battery_percent"),
                "Network": item.get(
                    "network_status",
                    item.get("connection_status", "UNKNOWN")
                ),
                "Activity / Status": item.get(
                    "activity",
                    item.get("status", "UNKNOWN")
                ),
                "Last Update": item.get("timestamp")
            })

        st.dataframe(
            pd.DataFrame(display_records),
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("Synthetic Entity Locations")

        map_data = pd.DataFrame([
            {
                "lat": item["latitude"],
                "lon": item["longitude"]
            }
            for item in latest_records
            if item.get("latitude") is not None
            and item.get("longitude") is not None
        ])

        if not map_data.empty:
            st.map(map_data, use_container_width=True)
        else:
            st.info("No valid location coordinates available.")

        st.divider()
        st.subheader("Recent Telemetry History")

        history_data = [
            {
                "Entity": item.get("entity_id"),
                "Type": item.get("entity_type"),
                "Battery (%)": item.get("battery_percent"),
                "Latitude": item.get("latitude"),
                "Longitude": item.get("longitude"),
                "Timestamp": item.get("timestamp")
            }
            for item in telemetry[:20]
        ]

        st.dataframe(
            pd.DataFrame(history_data),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Showing up to 100 stored records. "
            "Use Refresh Telemetry to retrieve the latest database updates."
        )

    else:
        st.warning("No live simulation telemetry records found.")



# ADMIN AUDIT LOG VIEWER
elif page == "Admin Audit Logs" and current_user["role"] == "ADMIN":

    st.header("Admin Audit Log Viewer")
    st.caption("System activity history retrieved from the audit database.")

    if st.button("Refresh Audit Logs"):
        st.rerun()

    audit_data, audit_error = load_admin_audit_logs(
        st.session_state["access_token"],
        limit=200
    )

    if audit_error == 401:
        st.error("Session expired or authentication failed. Please log in again.")

    elif audit_error == 403:
        st.error("Access denied. Admin permission is required.")

    elif audit_error == "CONNECTION_ERROR":
        st.error("Unable to connect to FastAPI. Check whether the backend is running.")

    elif audit_error is not None:
        st.error(f"Unable to retrieve audit logs. HTTP status: {audit_error}")

    elif audit_data is not None:

        records = audit_data.get("audit_logs", [])

        st.subheader("Audit Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Records", audit_data.get("total_records", 0))
        col2.metric(
            "Activity Types",
            len(set(item.get("action") for item in records))
        )
        col3.metric(
            "Modules",
            len(set(item.get("module_name") for item in records))
        )

        st.divider()
        st.subheader("Activity Filters")

        if records:

            for item in records:
                details = item.get("details")
                if isinstance(details, dict):
                    item["username"] = (
                        details.get("username")
                        or details.get("admin_username")
                        or "N/A"
                    )
                    item["details_display"] = json.dumps(details)
                else:
                    item["username"] = "N/A"
                    item["details_display"] = str(details)

            actions = sorted(set(item["action"] for item in records))
            modules = sorted(set(item["module_name"] for item in records))

            filter_col1, filter_col2 = st.columns(2)

            with filter_col1:
                selected_action = st.selectbox(
                    "Filter by Action",
                    ["All"] + actions
                )

            with filter_col2:
                selected_module = st.selectbox(
                    "Filter by Module",
                    ["All"] + modules
                )

            username_search = st.text_input(
                "Search Username",
                placeholder="Enter username..."
            )

            filtered_records = records

            if selected_action != "All":
                filtered_records = [
                    item for item in filtered_records
                    if item["action"] == selected_action
                ]

            if selected_module != "All":
                filtered_records = [
                    item for item in filtered_records
                    if item["module_name"] == selected_module
                ]

            if username_search.strip():
                filtered_records = [
                    item for item in filtered_records
                    if username_search.strip().lower()
                    in item["username"].lower()
                ]

            st.subheader("Audit Activity Records")

            display_data = [
                {
                    "ID": item.get("id"),
                    "Action": item.get("action"),
                    "Module": item.get("module_name"),
                    "Username": item.get("username"),
                    "Details": item.get("details_display"),
                    "Created At": item.get("created_at")
                }
                for item in filtered_records
            ]

            st.caption(
                f"Showing {len(filtered_records)} of "
                f"{len(records)} retrieved records."
            )

            st.dataframe(
                pd.DataFrame(display_data),
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No audit records are available yet.")


st.divider()

st.caption(
    "AI Defence Surveillance and Soldier Assistance System | "
    "Academic Simulation Project"
)

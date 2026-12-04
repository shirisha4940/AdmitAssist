
import streamlit as st
import pandas as pd

from utils.agent_logging import (
    get_agent_execution_logs,
    get_agent_statistics,
    get_agent_usage,
    filter_agent_logs
)


# =====================================
# CONFIGURED AI AGENTS
# =====================================

AGENTS = {

    "Supervisor Agent":
        "Routes student queries to specialist agents.",

    "Course Counselling Agent":
        "Provides university programme guidance.",

    "Eligibility Checker Agent":
        "Provides admission eligibility guidance.",

    "Document Verification Agent":
        "Analyses uploaded admission documents.",

    "Application Tracking Agent":
        "Retrieves student application status.",

    "Admission FAQ Agent":
        "Answers admission-related questions.",

    "Verification Agent":
        "Reviews and validates agent responses."
}


# =====================================
# AI AGENT MONITORING DASHBOARD
# =====================================

def show_agent_monitoring(client, user):

    if user["role"] != "admin":

        st.error("Access denied.")
        return

    st.title("AI Agent Monitoring")

    st.write(
        "Monitor multi-agent workflow execution, "
        "performance and human-review requirements."
    )

    if st.button("Refresh Dashboard"):

        st.rerun()

    # =====================================
    # RETRIEVE EXECUTION LOGS
    # =====================================

    with st.spinner("Loading agent execution logs..."):

        result = get_agent_execution_logs(client)

    if not result["success"]:

        st.error(result["message"])
        return

    logs = result["data"]

    stats = get_agent_statistics(logs)

    # =====================================
    # PERFORMANCE METRICS
    # =====================================

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Configured Agents",
        stats["configured_agents"]
    )

    col2.metric(
        "Total Executions",
        stats["total_executions"]
    )

    col3.metric(
        "Successful Executions",
        stats["successful_executions"]
    )

    col4.metric(
        "Failed Executions",
        stats["failed_executions"]
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Execution Success Rate",
        f"{stats['success_rate']:.2f}%"
        if logs else "N/A"
    )

    col2.metric(
        "Average Execution Time",
        f"{stats['average_execution_time_ms'] / 1000:.2f}s"
        if logs else "N/A"
    )

    col3.metric(
        "Human Review Required",
        stats["human_review_required"]
    )

    st.caption(
        "Execution success measures workflow completion, "
        "not the factual accuracy of AI responses."
    )

    st.divider()

    # =====================================
    # MONITORING TABS
    # =====================================

    overview_tab, history_tab, agents_tab = st.tabs([

        "Performance Overview",

        "Execution History",

        "Agent Directory"
    ])

    # =====================================
    # PERFORMANCE OVERVIEW
    # =====================================

    with overview_tab:

        if not logs:

            st.info(
                "No execution logs available yet."
            )

        else:

            col1, col2 = st.columns(2)

            with col1:

                st.subheader("Agent Routing Usage")

                usage = get_agent_usage(logs)

                usage_data = pd.DataFrame({

                    "Agent": list(usage.keys()),

                    "Executions": list(usage.values())
                })

                st.bar_chart(
                    usage_data,
                    x="Agent",
                    y="Executions",
                    color="#701F36"
                )

            with col2:

                st.subheader("Execution Results")

                status_data = pd.DataFrame({

                    "Status": [
                        "Success",
                        "Failed"
                    ],

                    "Executions": [
                        stats["successful_executions"],
                        stats["failed_executions"]
                    ]
                })

                st.bar_chart(
                    status_data,
                    x="Status",
                    y="Executions",
                    color="#C49A50"
                )

            st.divider()

            st.subheader("Human Review Analysis")

            review_required = sum(

                1 for log in logs

                if log.get(
                    "requires_human_review"
                ) is True
            )

            no_review = sum(

                1 for log in logs

                if log.get(
                    "requires_human_review"
                ) is False
            )

            unknown_review = (
                len(logs)
                - review_required
                - no_review
            )

            review_data = pd.DataFrame({

                "Review Status": [
                    "Human Review Required",
                    "No Human Review",
                    "Unknown"
                ],

                "Executions": [
                    review_required,
                    no_review,
                    unknown_review
                ]
            })

            st.bar_chart(
                review_data,
                x="Review Status",
                y="Executions",
                color="#701F36"
            )

            st.divider()

            # EXECUTION TIME TREND

            st.subheader("Execution Time Trend")

            time_rows = []

            for log in reversed(logs):

                duration = log.get(
                    "execution_time_ms"
                )

                if duration is not None:

                    time_rows.append({

                        "Execution":
                            len(time_rows) + 1,

                        "Time (Seconds)":
                            duration / 1000
                    })

            if time_rows:

                st.line_chart(
                    pd.DataFrame(time_rows),
                    x="Execution",
                    y="Time (Seconds)",
                    color="#701F36"
                )

            else:

                st.info(
                    "Execution timing data unavailable."
                )

    # =====================================
    # EXECUTION HISTORY
    # =====================================

    with history_tab:

        st.subheader("Agent Execution History")

        agent_names = sorted({

            log["agent_name"]

            for log in logs

            if log.get("agent_name")
        })

        col1, col2, col3 = st.columns(3)

        with col1:

            agent_filter = st.selectbox(
                "Select Agent",
                ["All Agents"] + agent_names
            )

        with col2:

            status_filter = st.selectbox(
                "Execution Status",
                [
                    "All Statuses",
                    "Success",
                    "Failed"
                ]
            )

        with col3:

            review_filter = st.selectbox(
                "Human Review",
                [
                    "All Executions",
                    "Human Review Required",
                    "No Human Review"
                ]
            )

        filtered = filter_agent_logs(

            logs,

            agent_filter,

            status_filter,

            review_filter
        )

        st.caption(
            f"Showing {len(filtered)} "
            f"of {len(logs)} executions"
        )

        rows = []

        for log in filtered:

            duration = log.get(
                "execution_time_ms"
            )

            review = log.get(
                "requires_human_review"
            )

            rows.append({

                "Agent":
                    log.get("agent_name"),

                "Route":
                    log.get("route"),

                "Status":
                    log.get("execution_status"),

                "Verification":
                    log.get("verification_status"),

                "Execution Time (s)":
                    round(duration / 1000, 2)
                    if duration is not None
                    else None,

                "Human Review":
                    "Required" if review is True
                    else "Not Required" if review is False
                    else "Unknown",

                "Executed At":
                    str(log.get("created_at") or "")[:19]
                    .replace("T", " ")
            })

        if rows:

            st.dataframe(
                pd.DataFrame(rows),
                hide_index=True,
                use_container_width=True
            )

            st.divider()

            st.subheader("Detailed Execution Workflow")

            options = {

                f"{log.get('agent_name')} | "
                f"{log['log_id']}": log

                for log in filtered
            }

            selected = st.selectbox(
                "Select Execution",
                list(options.keys())
            )

            log = options[selected]

            st.write(
                "**Selected Agent:**",
                log.get("agent_name")
            )

            st.write(
                "**Execution Route:**",
                log.get("route")
            )

            st.write(
                "**Verification Status:**",
                log.get("verification_status")
            )

            if log.get("execution_status") == "Success":

                st.success("Execution Successful")

            elif log.get("execution_status") == "Failed":

                st.error("Execution Failed")

            else:

                st.info("Execution status unavailable.")

            st.markdown("**Agent Execution Path**")

            path = log.get("execution_path") or []

            if isinstance(path, list) and path:

                for index, agent in enumerate(path):

                    with st.container(border=True):

                        st.markdown(
                            f"**Step {index + 1}**"
                        )

                        st.text(str(agent))

                    if index < len(path) - 1:

                        st.markdown("↓")

            else:

                st.info(
                    "Execution path unavailable."
                )

            if log.get(
                "requires_human_review"
            ) is True:

                st.warning(
                    "Human review is required "
                    "for this execution."
                )

            elif log.get(
                "requires_human_review"
            ) is False:

                st.info(
                    "No human review was requested "
                    "by the workflow."
                )

            else:

                st.info(
                    "Human-review status unavailable."
                )

        else:

            st.info(
                "No matching execution records."
            )

    # =====================================
    # AGENT DIRECTORY
    # =====================================

    with agents_tab:

        st.subheader("AdmitAssist Multi-Agent System")

        st.write(
            "Seven cooperating agents configured "
            "within the admission counselling system."
        )

        for index, (name, description) in enumerate(
            AGENTS.items(),
            start=1
        ):

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.markdown(
                        f"**{index}. {name}**"
                    )

                    st.write(description)

                with col2:

                    st.caption("Configured")

        st.info(
            "The Supervisor Agent routes queries to "
            "specialist agents. The Verification Agent "
            "reviews specialist responses, and uncertain "
            "cases can be escalated to human counsellors."
        )

    st.divider()

    st.caption(
        "Monitoring covers chatbot workflow executions. "
        "Logs contain application-reported metadata "
        "and are not tamper-proof audit records."
    )

    st.caption(
        "AdmitAssist Administration Portal | "
        "Independent Academic Project"
    )

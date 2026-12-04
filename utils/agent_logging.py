
import logging
import math

logger = logging.getLogger(__name__)


# =====================================
# SUPPORTED AGENT ROUTES
# =====================================

VALID_ROUTES = {

    "course_counselling",
    "eligibility_checker",
    "document_verification",
    "application_tracking",
    "admission_faq",
    "human_review",
    "unknown"
}


# =====================================
# RECORD AGENT EXECUTION
# =====================================

def record_agent_execution(
    client,
    result,
    execution_time_ms
):

    try:

        route = result.get("route", "unknown")

        if route not in VALID_ROUTES:

            route = "unknown"

        execution_path = result.get(
            "execution_path",
            []
        )

        if not isinstance(execution_path, list):

            execution_path = []

        execution_path = [

            str(agent)[:80]

            for agent in execution_path[:10]
        ]

        verification_status = str(

            result.get("verification_status")
            or "Unknown"

        )[:100]

        requires_human_review = bool(

            result.get(
                "requires_human_review",
                True
            )
        )

        execution_status = (

            "Success"

            if result.get("success", False)

            else "Failed"
        )

        execution_time_ms = float(
            execution_time_ms
        )

        if not math.isfinite(execution_time_ms):

            execution_time_ms = 0

        execution_time_ms = max(
            0,
            min(
                int(execution_time_ms),
                3600000
            )
        )

        # STORE EXECUTION METADATA

        response = client.rpc(

            "record_agent_execution",

            {

                "p_route": route,

                "p_execution_path":
                    execution_path,

                "p_verification_status":
                    verification_status,

                "p_requires_human_review":
                    requires_human_review,

                "p_execution_status":
                    execution_status,

                "p_execution_time_ms":
                    execution_time_ms
            }

        ).execute()

        return {

            "success": True,

            "log_id": response.data,

            "message":
                "Agent execution recorded successfully."
        }

    except Exception:

        logger.warning(
            "Unable to record agent execution."
        )

        return {

            "success": False,

            "message":
                "Agent execution logging failed."
        }


# =====================================
# RETRIEVE AGENT EXECUTION LOGS
# =====================================

def get_agent_execution_logs(client):

    try:

        logs = []

        page_size = 500

        offset = 0

        while True:

            response = (

                client.table("agent_logs")

                .select(
                    "log_id,agent_name,route,"
                    "execution_path,"
                    "verification_status,"
                    "requires_human_review,"
                    "execution_status,"
                    "execution_time_ms,"
                    "created_at"
                )

                .order(
                    "created_at",
                    desc=True
                )

                .order("log_id")

                .range(
                    offset,
                    offset + page_size - 1
                )

                .execute()
            )

            records = response.data or []

            logs.extend(records)

            if len(records) < page_size:

                break

            offset += page_size

        return {

            "success": True,

            "data": logs
        }

    except Exception:

        return {

            "success": False,

            "message":
                "Unable to retrieve agent execution logs.",

            "data": []
        }


# =====================================
# AGENT PERFORMANCE STATISTICS
# =====================================

def get_agent_statistics(logs):

    total = len(logs)

    successful = sum(

        1 for log in logs

        if log.get("execution_status")
        == "Success"
    )

    failed = sum(

        1 for log in logs

        if log.get("execution_status")
        == "Failed"
    )

    human_review = sum(

        1 for log in logs

        if log.get("requires_human_review")
        is True
    )

    execution_times = [

        log["execution_time_ms"]

        for log in logs

        if log.get("execution_time_ms")
        is not None
    ]

    average_time = (

        sum(execution_times)
        / len(execution_times)

        if execution_times

        else 0
    )

    success_rate = (

        successful / total * 100

        if total

        else 0
    )

    return {

        "configured_agents": 7,

        "total_executions": total,

        "successful_executions": successful,

        "failed_executions": failed,

        "human_review_required": human_review,

        "success_rate": round(
            success_rate,
            2
        ),

        "average_execution_time_ms": round(
            average_time,
            2
        )
    }


# =====================================
# AGENT USAGE STATISTICS
# =====================================

def get_agent_usage(logs):

    usage = {}

    for log in logs:

        agent_name = (

            log.get("agent_name")
            or "Unknown Agent"
        )

        usage[agent_name] = (

            usage.get(agent_name, 0) + 1
        )

    return usage


# =====================================
# FILTER EXECUTION LOGS
# =====================================

def filter_agent_logs(

    logs,

    agent_filter="All Agents",

    status_filter="All Statuses",

    review_filter="All Executions"

):

    filtered = []

    for log in logs:

        if agent_filter != "All Agents":

            if log.get("agent_name") != agent_filter:

                continue

        if status_filter != "All Statuses":

            if log.get("execution_status") != status_filter:

                continue

        if review_filter == "Human Review Required":

            if log.get("requires_human_review") is not True:

                continue

        if review_filter == "No Human Review":

            if log.get("requires_human_review") is not False:

                continue

        filtered.append(log)

    return filtered

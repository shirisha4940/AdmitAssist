
import time
import logging

from agents.workflow import run_admission_workflow
from utils.agent_logging import record_agent_execution

logger = logging.getLogger(__name__)


# =====================================
# MONITORED ADMISSION WORKFLOW
# =====================================

def run_monitored_workflow(
    client,
    student_id,
    user_query,
    document_id=None,
    allow_sample_document_ai=False
):

    start_time = time.perf_counter()

    # =====================================
    # EXECUTE LANGGRAPH WORKFLOW
    # =====================================

    try:

        result = run_admission_workflow(

            client=client,

            student_id=student_id,

            user_query=user_query,

            document_id=document_id,

            allow_sample_document_ai=(
                allow_sample_document_ai
            )
        )

    except Exception:

        logger.warning(
            "Admission workflow execution failed."
        )

        result = {

            "success": False,

            "route": "unknown",

            "final_response": (
                "Unable to complete your request. "
                "Please try again or contact a counsellor."
            ),

            "requires_human_review": True,

            "execution_path": [],

            "verification_status": "Execution Failed"
        }

    # =====================================
    # CALCULATE EXECUTION TIME
    # =====================================

    end_time = time.perf_counter()

    execution_time_ms = int(

        (end_time - start_time) * 1000
    )

    result["execution_time_ms"] = (
        execution_time_ms
    )

    # =====================================
    # STORE EXECUTION LOG
    # =====================================

    log_result = record_agent_execution(

        client=client,

        result=result,

        execution_time_ms=execution_time_ms
    )

    result["logging_success"] = (
        log_result.get("success", False)
    )

    result["log_id"] = log_result.get(
        "log_id"
    )

    return result

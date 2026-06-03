from fastapi import APIRouter
from pydantic import BaseModel
import pandas as pd

# =========================================
# SERVICES
# =========================================

from app.services.supervisor_service import (
    decide_agents
)

from app.services.openai_service import (
    generate_sql
)

from app.services.databricks_service import (
    run_query
)

from app.services.chart_service import (
    suggest_chart
)

from app.services.summary_service import (
    generate_summary
)

from app.services.assistant_service import (
    assistant_agent
)

from app.services.orchestration import (
    run_analysis_graph
)

# =========================================
# ROUTER
# =========================================

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)

# =========================================
# REQUEST MODEL
# =========================================

class QueryRequest(BaseModel):

    question: str
    history:list=[]


# =========================================
# SQL SAFETY
# =========================================

FORBIDDEN_SQL = {

    "DELETE",
    "DROP",
    "UPDATE",
    "INSERT",
    "ALTER",
    "TRUNCATE"

}


def validate_sql(sql):

    sql_upper = sql.upper()

    for keyword in FORBIDDEN_SQL:

        if keyword in sql_upper:

            return False, keyword

    return True, None


# =========================================
# MAIN ROUTE
# =========================================

@router.post("/query")
async def analyze_data(request: QueryRequest):
    user_question = (request.question)
    # Delegate to lang_graph orchestrator which preserves the same outputs
    result = run_analysis_graph(user_question, request.history)

    # If the orchestrator returned an error, forward it unchanged
    if isinstance(result, dict) and result.get("error"):
        return result

    return result
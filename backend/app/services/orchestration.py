from typing import Any, Callable, Dict, List, Optional
import pandas as pd

# Lightweight node/graph orchestration for clearer organization
# This is intentionally minimal: nodes wrap existing service calls


class Node:
    def __init__(self, name: str, fn: Callable[..., Any]):
        self.name = name
        self.fn = fn
        self.output = None

    def run(self, **kwargs):
        self.output = self.fn(**kwargs)
        return self.output


class Graph:
    def __init__(self):
        self.nodes: List[Node] = []

    def add(self, node: Node):
        self.nodes.append(node)

    def run(self, context: Dict[str, Any]):
        for node in self.nodes:
            # each node receives the shared context and may update it
            out = node.run(**context)

            # if node returns dict, merge into context
            if isinstance(out, dict):
                context.update(out)

            # stop execution early on error
            if context.get("error"):
                return context

        return context



# uses the Graph/Node abstractions for clarity and organization.
def run_analysis_graph( question: str, history: Optional[List[dict]] = None,):
    from app.services.supervisor_service import decide_agents
    from app.services.openai_service import generate_sql
    from app.services.databricks_service import run_query
    from app.services.chart_service import suggest_chart
    from app.services.summary_service import generate_summary
    from app.services.assistant_service import assistant_agent

    history = history or []

    # shared context
    context: Dict[str, Any] = {
        "user_question": question,
        "chat_history": history,
        "generated_sql": None,
        "selected_tables": None,
        "data": None,
        "df": None,
        "summary": None,
        "chart_type": None,
        "selected_agents": [],
    }

    graph = Graph()

    # Supervisor node
    def _supervisor_node(user_question, chat_history, **kwargs):
        agents = decide_agents(user_question, chat_history)
        return {"selected_agents": agents}

    # SQL generation node
    def _sql_node(user_question, chat_history, selected_agents, **kwargs):
        if "chart" in selected_agents and "sql" not in selected_agents:
            selected_agents = selected_agents + ["sql"]

        if "sql" not in selected_agents:
            return {}

        sql_result = generate_sql(user_question, chat_history)
        generated_sql = sql_result.get("sql_query")
        selected_tables = sql_result.get("selected_tables")

        # basic SQL safety check (mirror analytics.validate_sql behavior)
        FORBIDDEN_SQL = {

            "DELETE",
            "DROP",
            "UPDATE",
            "INSERT",
            "ALTER",
            "TRUNCATE"

        }

        def validate_sql_local(sql):

            sql_upper = sql.upper()

            for keyword in FORBIDDEN_SQL:

                if keyword in sql_upper:

                    return False, keyword

            return True, None

        if generated_sql:
            safe, keyword = validate_sql_local(generated_sql)

            if not safe:
                return {"error": f"Unsafe SQL detected: {keyword}"}

        # execute query and produce dataframe
        if generated_sql:
            data = run_query(generated_sql)
            df = pd.DataFrame(data["rows"], columns=data["columns"]) if data and data.get("rows") is not None else None
        else:
            data = None
            df = None

        return {
            "generated_sql": generated_sql,
            "selected_tables": selected_tables,
            "data": data,
            "df": df,
        }

    # Chart node
    def _chart_node(selected_agents, data, **kwargs):
        if "chart" not in selected_agents or not data:
            return {}

        rows = data.get("rows")
        columns = data.get("columns")

        if not rows or not columns or len(columns) != 2:
            return {"chart_type": None}

        try:
            chart_type = suggest_chart(columns)
        except Exception:
            chart_type = None

        if chart_type == "table":
            return {"chart_type": None}

        return {"chart_type": chart_type}

    # Summary node
    def _summary_node(selected_agents, df, user_question, chat_history, **kwargs):
        if "summary" not in selected_agents or df is None:
            return {}

        try:
            summary = generate_summary(user_question, df, chat_history)
        except Exception:
            summary = None

        return {"summary": summary}

    # Assistant node (final)
    def _assistant_node(user_question, data, summary, chart_type, chat_history, **kwargs):
        try:
            assistant_response = assistant_agent(
                question=user_question,
                sql_result=(data if data else None),
                summary=summary,
                chart_type=chart_type,
                chat_history=chat_history,
            )
        except Exception:
            assistant_response = "I completed the analysis."

        return {"assistant_response": assistant_response}

    # Add nodes to graph in logical order
    graph.add(Node("supervisor", _supervisor_node))
    graph.add(Node("sql_generator", _sql_node))
    graph.add(Node("chart", _chart_node))
    graph.add(Node("summary", _summary_node))
    graph.add(Node("assistant", _assistant_node))

    result_context = graph.run(context)

    # Build final payload matching previous route behavior
    payload = {
        "question": question,
        "selected_agents": result_context.get("selected_agents", []),
        "assistant_response": result_context.get("assistant_response"),
    }

    if result_context.get("generated_sql"):
        payload["generated_sql"] = result_context.get("generated_sql")

    if result_context.get("selected_tables"):
        payload["selected_tables"] = result_context.get("selected_tables")

    if result_context.get("data"):
        payload["data"] = result_context.get("data")

    if result_context.get("chart_type"):
        payload["chart_type"] = result_context.get("chart_type")

    if result_context.get("summary"):
        payload["summary"] = result_context.get("summary")

    if result_context.get("df") is not None:
        payload["df"] = result_context.get("df").to_dict(orient="records")

    return payload

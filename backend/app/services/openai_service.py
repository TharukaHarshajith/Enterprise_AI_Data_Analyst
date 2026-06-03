import os
import re
import textwrap
from functools import lru_cache
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from databricks import sql
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

DATABRICKS_HOST = os.getenv("DATABRICKS_SERVER_HOSTNAME")
DATABRICKS_HTTP_PATH = os.getenv("DATABRICKS_HTTP_PATH")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_ACCESS_TOKEN")

CATALOG = "olist_lakehouse"
SCHEMA = "gold"

SQL_FENCE_RE = re.compile(r"```(?:sql)?|```", re.IGNORECASE)
PRODUCT_ID_RE = re.compile(r"\b[a-f0-9]{32}\b", re.IGNORECASE)

SINGLE_REFERENCE_PHRASES = [
    "that product",
    "this product",
    "the product",
    "that item",
    "this item",
    "that one",
    "this one",
]

PLURAL_REFERENCE_PHRASES = [
    r"those three",
    r"these three",
    r"those products",
    r"these products",
    r"those",
    r"these",
    r"them",
    r"the top three",
    r"top three",
]


def get_connection() -> Any:
    return sql.connect(
        server_hostname=DATABRICKS_HOST,
        http_path=DATABRICKS_HTTP_PATH,
        access_token=DATABRICKS_TOKEN,
    )


@lru_cache(maxsize=1)
def get_schema_cache() -> Dict[str, List[Dict[str, str]]]:
    schema_cache: Dict[str, List[Dict[str, str]]] = {}

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(f"SHOW TABLES IN {CATALOG}.{SCHEMA}")
            tables = cursor.fetchall()

            for table in tables:
                table_name = table[1]
                if not table_name:
                    continue

                cursor.execute(f"DESCRIBE {CATALOG}.{SCHEMA}.{table_name}")
                columns = cursor.fetchall()

                schema_cache[table_name] = [
                    {"name": col[0], "type": col[1]}
                    for col in columns
                    if col[0] and not col[0].startswith("#")
                ]

    return schema_cache


def build_schema_text(selected_tables: List[str]) -> str:
    schema_cache = get_schema_cache()
    lines: List[str] = []

    for table_name in selected_tables:
        if table_name not in schema_cache:
            continue

        lines.append(f"Table: {CATALOG}.{SCHEMA}.{table_name}")
        for column in schema_cache[table_name]:
            lines.append(f"- {column['name']} ({column['type']})")

    return "\n".join(lines)


def _call_openai(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return response.choices[0].message.content.strip()


def select_relevant_tables(user_question: str) -> List[str]:
    schema_cache = get_schema_cache()
    table_descriptions = []

    for table_name, columns in schema_cache.items():
        cols = ", ".join(col["name"] for col in columns)
        table_descriptions.append(f"Table: {table_name}\nColumns: {cols}")

    available_tables = "\n".join(table_descriptions)
    prompt = textwrap.dedent(
        f"""
        You are a Table Selection Agent.
        Select ONLY the most relevant tables needed to answer the user question.
        Return ONLY comma separated table names. Do NOT explain anything.

        Available Tables:
        {available_tables}

        User Question:
        {user_question}
        """
    )

    selected_tables = _call_openai(prompt)
    return [
        table.strip()
        for table in selected_tables.split(",")
        if table.strip() in schema_cache
    ]


def resolve_context(
    user_question: str,
    chat_history: Optional[List[Dict[str, Any]]] = None,
) -> str:
    if not chat_history:
        return user_question

    latest_product_ids: List[str] = []
    for message in reversed(chat_history):
        if message.get("role") != "assistant":
            continue

        content = message.get("content", "")
        ids = PRODUCT_ID_RE.findall(content)
        if ids:
            latest_product_ids = ids
            break

    if not latest_product_ids:
        return user_question

    updated_question = user_question
    if len(latest_product_ids) == 1:
        product_id = latest_product_ids[0]
        for phrase in SINGLE_REFERENCE_PHRASES:
            updated_question = re.sub(
                re.escape(phrase),
                f"product_id '{product_id}'",
                updated_question,
                flags=re.IGNORECASE,
            )
    else:
        quoted_ids = ", ".join(f"'{pid}'" for pid in latest_product_ids)
        in_clause = f"product_id IN ({quoted_ids})"
        for phrase in PLURAL_REFERENCE_PHRASES:
            updated_question = re.sub(
                phrase,
                in_clause,
                updated_question,
                flags=re.IGNORECASE,
            )

    return updated_question


def generate_sql(
    user_question: str,
    chat_history: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    chat_history = chat_history or []
    resolved_question = resolve_context(user_question, chat_history)
    selected_tables = select_relevant_tables(resolved_question)
    schema_text = build_schema_text(selected_tables)

    prompt = textwrap.dedent(
        f"""
        You are an expert SQL generator.
        Generate ONLY raw SQL query.

        Rules:
        - Do NOT use markdown
        - Do NOT explain anything
        - Do NOT use ```sql
        - Use ONLY the provided tables
        - Always use fully qualified table names

        Database Schema:
        {schema_text}

        User Question:
        {resolved_question}
        """
    )

    sql_query = _call_openai(prompt)
    sql_query = SQL_FENCE_RE.sub("", sql_query).strip()

    return {"selected_tables": selected_tables, "sql_query": sql_query}


def execute_sql(sql_query: str) -> Dict[str, Any]:
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql_query)
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]

    return {"columns": columns, "rows": rows}


if __name__ == "__main__":
    question = (
        "What are the top 5 products "
        "by total sales revenue?"
    )

    result = generate_sql(question)

    print("\nSELECTED TABLES:")
    print(result["selected_tables"])

    print("\nGENERATED SQL:")
    print(result["sql_query"])

    query_result = execute_sql(result["sql_query"])
    print("\nQUERY RESULT:")
    print(query_result)

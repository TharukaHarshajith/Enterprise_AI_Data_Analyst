from databricks import sql
import os
from dotenv import load_dotenv

load_dotenv()

def run_query(query):

    connection = sql.connect(
        server_hostname=os.getenv("DATABRICKS_SERVER_HOSTNAME"),
        http_path=os.getenv("DATABRICKS_HTTP_PATH"),
        access_token=os.getenv("DATABRICKS_ACCESS_TOKEN")
    )

    cursor = connection.cursor()

    cursor.execute(query)

    result = cursor.fetchall()

    columns = [desc[0] for desc in cursor.description]

    cursor.close()
    connection.close()

    return {
        "columns": columns,
        "rows": result
    }
from openai import OpenAI
from dotenv import load_dotenv
import os
import json

# =====================================
# LOAD ENV
# =====================================

load_dotenv()

# =====================================
# OPENAI CLIENT
# =====================================

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# =====================================
# SUPERVISOR AGENT
# =====================================

def decide_agents(question, chat_history=None):

    history_text = ""
    if chat_history:
        recent_history = chat_history[-8:]
        history_lines = []
        for msg in recent_history:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_lines.append(f"{role}: {content}")

        if history_lines:
            history_text = "\nConversation History:\n" + "\n".join(history_lines) + "\n"

    system_prompt = """
You are an Enterprise AI Supervisor Agent.

Your task is to decide which agents
should process the user's request.

Available agents:

1. assistant
- ALWAYS REQUIRED
- Final conversational layer
- Answers users naturally
- Uses outputs from other agents
- Handles greetings and normal chat

2. sql
- Generates SQL
- Only use if database access or data retrieval is required
- Use always if chart agent is selected since it needs data

Examples:
"What were total sales last month?"
"Top customers"
"Average revenue"

3. chart
- Creates visualizations

Use for:
trends
comparisons
rankings
distributions
graphs
visual analysis

Examples:
"show sales trend"
"visualize revenue"
"top products"
"compare product sales"
"sales distribution by region"
"rank categories by revenue"

4. summary
- Produces business insights
- Use if user needs analysis, insights, recommendations, or executive summary

Use for:
analysis
recommendations
trends
executive insights
explanations

Examples:
"explain sales performance"
"what insights can you give?"

Rules:

- assistant MUST always exist
- sql only if database query needed
- chart if the answer is best shown visually
- summary only if insights needed

{history_text}Return ONLY valid JSON

Example 1:

    {
        "agents":[
            "assistant",
            "sql",
            "summary"
        ]
    }

Example 2:

    {
        "agents":[
            "assistant",
            "sql",
            "chart"
        ]
    }

"""

    system_prompt = system_prompt.replace("{history_text}", history_text)

    response = client.chat.completions.create(

        model="gpt-4o-mini",

        messages=[

            {
                "role":"system",
                "content":system_prompt
            },

            {
                "role":"user",
                "content":question
            }
        ],

        temperature=0
    )

    content = (
        response
        .choices[0]
        .message
        .content
        .strip()
    )

    # remove markdown if model adds it

    content = (
        content
        .replace("```json","")
        .replace("```","")
        .strip()
    )

    try:

        parsed = json.loads(content)

        agents = parsed.get(
            "agents",
            []
        )

        # assistant always required

        if "assistant" not in agents:

            agents.insert(
                0,
                "assistant"
            )

        normalized = question.lower()
        chart_triggers = [
            "chart",
            "visual",
            "plot",
            "graph",
            "visualize",
            "trend",
            "compare",
            "comparison",
            "top ",
            "best ",
            "worst ",
            "highest",
            "lowest",
            "rank",
            "ranked",
            "distribution",
            "breakdown",
            "share",
            "vs",
            "versus",
            "compare to",
            "compare with",
            "by "
        ]

        if any(token in normalized for token in chart_triggers):
            if "chart" not in agents:
                agents.append("chart")
            if "sql" not in agents:
                agents.append("sql")

        return agents

    except Exception as e:

        print(
            f"Supervisor Error:{e}"
        )

        # safest fallback

        return ["assistant"]
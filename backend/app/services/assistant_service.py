from openai import OpenAI
from dotenv import load_dotenv
import os

# =====================================
# LOAD ENV
# =====================================

load_dotenv()

# =====================================
# CLIENT
# =====================================

client = OpenAI(
    api_key=os.getenv(
        "OPENAI_API_KEY"
    )
)


# =====================================
# ASSISTANT AGENT
# =====================================

def assistant_agent(
        question,
        sql_result=None,
        summary=None,
        chart_type=None,
        chat_history=None
):

    # ================================
    # BUILD MEMORY
    # ================================

    history_text = ""

    if chat_history:

        # keep recent messages only
        recent_history = chat_history[-8:]

        for msg in recent_history:

            role = msg.get(
                "role",
                "user"
            )

            content = msg.get(
                "content",
                ""
            )

            history_text += (
                f"{role}: {content}\n"
            )

    # ================================
    # SYSTEM MESSAGE
    # ================================

    system_prompt = """
You are an Enterprise AI Assistant.

Responsibilities:

- Speak naturally and professionally
- Maintain conversation continuity
- Remember previous discussion context
- Explain business insights clearly
- Use SQL and summary results if available
- Answer greetings and casual chat
- Never mention internal agents,
routing logic, or implementation details

When analytical results exist:
- explain findings naturally
- provide insight
- suggest actions when useful
- if a chart_type is present, treat the chart as rendered by the application
- never say you cannot create charts directly

Keep responses concise and conversational.
"""

    # ================================
    # USER CONTEXT
    # ================================

    # If a business summary already exists, instruct the assistant NOT to generate
    # another full summary. Instead, reference the existing summary (for example,
    # "See the summary below for key points") or offer a one-sentence remark about
    # it. If no summary is provided, the assistant may include a concise summary
    # when helpful.
    if summary:
        summary_instruction = (
            "There is an existing Business Summary below. Do NOT generate a new full "
            "summary. Instead, reference the provided summary (e.g., 'See the summary "
            "below for key points') or offer at most a one-sentence remark about it. "
            "Do not repeat the full summary."
        )
    else:
        summary_instruction = (
            "No Business Summary is provided. You may include a concise summary of the "
            "key findings when helpful. Keep it brief and do not add unnecessary detail."
        )

    user_prompt = f"""
Previous Conversation:

{history_text}

Current Question:

{question}

SQL Results:

{sql_result}

Business Summary:

{summary}

Chart Type:

{chart_type}

{summary_instruction}

Generate a helpful response.
If chart_type is provided, describe the chart as already displayed and do not mention any chart creation limitations.
"""

    # ================================
    # OPENAI
    # ================================

    response = client.chat.completions.create(

        model="gpt-4o-mini",

        messages=[

            {
                "role":"system",
                "content":system_prompt
            },

            {
                "role":"user",
                "content":user_prompt
            }

        ],

        temperature=0.5
    )

    return (
        response
        .choices[0]
        .message
        .content
    )
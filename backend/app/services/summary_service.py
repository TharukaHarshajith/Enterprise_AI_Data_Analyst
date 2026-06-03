from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

def generate_summary(question, dataframe, chat_history=None):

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

    data_text = dataframe.to_string(index=False)

    prompt = f"""
    You are an enterprise business analyst.

    {history_text}
    User Question:
    {question}

    Query Result Data:
    {data_text}

    Generate:
    - executive summary
    - key insights
    - trends
    - business interpretation

    Keep response concise and professional.
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    summary = response.choices[0].message.content.strip()

    return summary
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import time
import pathlib

# =========================================
# PAGE CONFIG
# =========================================

st.set_page_config(
    page_title="Enterprise AI Analytics Copilot",
    layout="wide",
    initial_sidebar_state="collapsed"
)





# =========================================
# CUSTOM CSS
# =========================================

# Load CSS from external file so styles are editable separately
css_path = pathlib.Path(__file__).parent / "assets" / "styles" / "custom.css"
if css_path.exists():
    with open(css_path, "r", encoding="utf-8") as f:
        css = f.read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
else:
    st.markdown("<!-- custom css not found -->", unsafe_allow_html=True)

# =========================================
# TITLE
# =========================================
st.markdown(
"""
<div class="app-header">
<h1>Enterprise Analytics Copilot</h1>
<p>AI-powered business intelligence and conversational analytics</p>
</div>
""",
unsafe_allow_html=True
)
#st.caption(
#"Ask questions, explore insights, and analyze enterprise data."
#)

# =========================================
# SESSION
# =========================================

if "messages" not in st.session_state:
    st.session_state.messages=[]


# =========================================
# HELPERS
# =========================================

def render_user(text):

    st.markdown(
    f"""
    <div class='user-message'>
    {text}
    </div>
    """,
    unsafe_allow_html=True
    )


def render_assistant(text):

    st.markdown(
    f"""
    <div class='assistant-message'>
    {text}
    </div>
    """,
    unsafe_allow_html=True
    )


def render_chart(chart_type, df):

    if df is None or df.empty:
        return

    cols = df.columns.tolist()

    if len(cols) < 2:
        return

    chart_type = str(chart_type or "").lower().strip()

    if chart_type not in {"bar", "line"}:
        first_col = cols[0].lower()
        if any(token in first_col for token in ["date", "month", "year", "time", "day"]):
            chart_type = "line"
        else:
            chart_type = "bar"

    fig = None

    try:
        if chart_type == "bar":
            fig = px.bar(
                df,
                x=cols[0],
                y=cols[1],
                title=f"{cols[1]} by {cols[0]}",
                labels={cols[0]: cols[0], cols[1]: cols[1]}
            )
        elif chart_type == "line":
            fig = px.line(
                df,
                x=cols[0],
                y=cols[1],
                title=f"{cols[1]} trend over {cols[0]}",
                labels={cols[0]: cols[0], cols[1]: cols[1]}
            )

        if fig is not None:
            fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )
    except Exception:
        st.error("Unable to render chart. Showing raw results instead.")
        st.dataframe(df, use_container_width=True)


def render_extra(message):

    if "generated_sql" in message:

        with st.expander(
            "Generated SQL"
        ):

            st.code(
                message["generated_sql"],
                language="sql"
            )

    if "df" in message:

        with st.expander(
            "Query Results"
        ):

            st.dataframe(
                message["df"],
                use_container_width=True
            )

    if (
        "chart_type" in message
        and "df" in message
    ):

        render_chart(
            message["chart_type"],
            message["df"]
        )

    if "summary" in message:

        st.markdown(
            "### Insights"
        )

        st.success(
            message["summary"]
        )


# Helper to stream assistant responses
def stream_response(text, by_words=True, delay=0.03):
    """Yield chunks of `text` with a small delay to simulate typing.

    - by_words: yield word-by-word (keeps Markdown tokens intact better than char-by-char)
    - delay: seconds to sleep between yields
    """
    if not text:
        return

    if by_words:
        parts = text.split(" ")
        for i, p in enumerate(parts):
            # add a space after every word except maybe the last
            chunk = p + (" " if i < len(parts) - 1 else "")
            yield chunk
            time.sleep(delay)
    else:
        for ch in text:
            yield ch
            time.sleep(delay)


# =========================================
# WELCOME SCREEN
# =========================================
placeholder_copilot=st.empty()
if len(st.session_state.messages)==0:

    placeholder_copilot.markdown(
        """
        <div class="copilot-welcome">

        <h2>AI Analytics Copilot</h2>

        <p>
        Ask questions about your business data
        </p>

        <div class="feature-badges">
        <span>Databricks Powered</span>
        <span>Multi-Agent AI</span>
        <span>Business Insights</span>
        </div>

        </div>
        """,
        unsafe_allow_html=True
        )


# =========================================
# CHAT HISTORY
# =========================================

for msg in st.session_state.messages:

    if msg["role"]=="user":
        placeholder_copilot=st.empty()
        render_user(
            msg["content"]
        )

    else:
        placeholder_copilot=st.empty()
        render_assistant(
            msg["content"]
        )

        render_extra(
            msg
        )


# =========================================
# INPUT
# =========================================

prompt=st.chat_input(
    "Ask business question..."
)

if prompt:
    placeholder_copilot.empty()
    user_message={

        "role":"user",
        "content":prompt
    }

    st.session_state.messages.append(
        user_message
    )

    render_user(prompt)

    placeholder=st.empty()

    placeholder.markdown(
    """
    <div class='assistant-message'>
    <span class='thinking-text'>Thinking<span class='thinking-dots'></span></span>
    </div>
    """,
    unsafe_allow_html=True
    )

    # =====================================
    # API
    # =====================================

    try:

        # =====================================
        # MEMORY CLEANING
        # keep only role + content
        # =====================================

        chat_history=[]

        for msg in st.session_state.messages:

            chat_history.append({

                "role":msg["role"],

                "content":
                msg.get(
                    "content",
                    ""
                )

            })


        response=requests.post(

            "http://127.0.0.1:8000/analytics/query",

            json={

                "question":prompt,

                "history":chat_history
            }
        )

        result=response.json()

    except Exception as e:

        placeholder.empty()

        st.error(
            f"{e}"
        )

        st.stop()

    placeholder.empty()

    if "error" in result:

        st.error(
            result["error"]
        )

    else:

        assistant_message={

            "role":"assistant",

            "content":
            result.get(
                "assistant_response",
                "Done"
            )
        }

        # SQL optional

        if "generated_sql" in result:

            assistant_message[
                "generated_sql"
            ]=result[
                "generated_sql"
            ]

        # dataframe optional

        if "data" in result:

            df=pd.DataFrame(

                result["data"]["rows"],

                columns=result["data"]["columns"]

            )

            assistant_message["df"]=df

        if "chart_type" in result:

            assistant_message[
                "chart_type"
            ]=result[
                "chart_type"
            ]

        if "summary" in result:

            assistant_message[
                "summary"
            ]=result[
                "summary"
            ]

        # =================================
        # stream response
        # =================================
        # =================================
        # BUILD ASSISTANT MESSAGE
        # =================================

        assistant_message = {

            "role":"assistant",

            "content":
            result.get(
                "assistant_response",
                "Done"
            )
        }


        if "generated_sql" in result:

            assistant_message[
                "generated_sql"
            ] = result[
                "generated_sql"
            ]


        if "data" in result:

            df = pd.DataFrame(

                result["data"]["rows"],

                columns=result["data"]["columns"]
            )

            assistant_message["df"] = df


        if "chart_type" in result:

            assistant_message[
                "chart_type"
            ] = result[
                "chart_type"
            ]


        if "summary" in result:

            assistant_message[
                "summary"
            ] = result[
                "summary"
            ]


        # =================================
        # STREAM RESPONSE (ChatGPT-style)
        # - animate only this latest assistant response
        # - preserve markdown
        # - store full response after animation completes
        # =================================

        full_text = assistant_message.get("content", "")

        # Use Streamlit's chat_message container so styling matches assistant
        with st.chat_message("assistant"):
            # Prefer st.write_stream() when available (newer Streamlit versions)
            if hasattr(st, "write_stream"):
                try:
                    for chunk in stream_response(full_text, by_words=True, delay=0.03):
                        # write_stream may accept incremental chunks; if it errors, fallback
                        st.write_stream(chunk)
                except Exception:
                    # fallback to manual progressive markdown updates
                    placeholder = st.empty()
                    progressive = ""
                    for chunk in stream_response(full_text, by_words=True, delay=0.03):
                        progressive += chunk
                        placeholder.markdown(progressive, unsafe_allow_html=False)
            else:
                # Older Streamlit: update a single markdown placeholder progressively
                placeholder = st.empty()
                progressive = ""
                for chunk in stream_response(full_text, by_words=True, delay=0.03):
                    progressive += chunk
                    placeholder.markdown(progressive, unsafe_allow_html=False)

        # Render extra content (charts, SQL, dataframes) after the assistant message
        render_extra(assistant_message)

        # Save the full assistant response into session state after streaming
        st.session_state.messages.append(assistant_message)
import streamlit as st
from pathlib import Path
import sqlite3
from sqlalchemy import create_engine

from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain_experimental.sql import SQLDatabaseChain

# -------------------- STREAMLIT CONFIG --------------------
st.set_page_config(page_title="Langchain: Chat with SQL Database Agent", layout="wide")
st.title("Langchain: Chat with SQL Database Agent")

st.sidebar.header("Configuration")

# -------------------- DB OPTIONS --------------------
LOCALDB = "USE_LOCALDB"
MYSQL = "USE_MYSQL"

radio_options = [
    "Use SQLite database (Student.db)",
    "Connect to MySQL database"
]

selected_option = st.sidebar.radio(
    "Choose Database",
    radio_options
)

db_uri = LOCALDB if selected_option == radio_options[0] else MYSQL

# -------------------- MYSQL INPUTS --------------------
mysql_host = mysql_user = mysql_password = mysql_db = None

if db_uri == MYSQL:
    mysql_host = st.sidebar.text_input("MySQL Host", value="localhost")
    mysql_user = st.sidebar.text_input("MySQL User", value="root")
    mysql_password = st.sidebar.text_input("MySQL Password", type="password")
    mysql_db = st.sidebar.text_input("MySQL Database")

# -------------------- GROQ API KEY --------------------
api_key = st.sidebar.text_input(
    "Groq API Key",
    type="password"
)

if not api_key:
    st.warning("Please enter your Groq API key")
    st.stop()

# -------------------- DATABASE CONFIG --------------------
@st.cache_resource
def configure_db(
    db_uri,
    mysql_host=None,
    mysql_user=None,
    mysql_password=None,
    mysql_db=None
):
    if db_uri == LOCALDB:
        db_path = (Path(__file__).parent / "student.db").absolute()

        creator = lambda: sqlite3.connect(
            f"file:{db_path}?mode=ro",
            uri=True
        )

        engine = create_engine(
            "sqlite:///",
            creator=creator
        )

        return SQLDatabase(engine)

    else:
        if not all([mysql_host, mysql_user, mysql_password, mysql_db]):
            st.error("Please fill all MySQL details")
            st.stop()

        return SQLDatabase.from_uri(
            f"mysql+mysqlconnector://{mysql_user}:{mysql_password}@{mysql_host}/{mysql_db}"
        )

db = configure_db(
    db_uri,
    mysql_host,
    mysql_user,
    mysql_password,
    mysql_db
)

# -------------------- LLM --------------------
llm = ChatGroq(
    groq_api_key=api_key,
    model_name="llama-3.1-8b-instant",
    temperature=0,
    streaming=False
)

# -------------------- SQL CHAIN --------------------
from langchain_core.prompts import PromptTemplate

CUSTOM_SQL_PROMPT = PromptTemplate.from_template(
    """
You are an expert data analyst.

Given an input question:
1. Generate a correct SQL query
2. Execute it on the database
3. Return ONLY the final answer in natural language
4. DO NOT show SQLQuery, Question, or SQLResult
5. If multiple rows are returned, summarize clearly

Question: {input}
"""
)

sql_chain = SQLDatabaseChain.from_llm(
    llm=llm,
    db=db,
    prompt=CUSTOM_SQL_PROMPT,
    verbose=False,
    return_intermediate_steps=False,
    use_query_checker=True
)


# -------------------- CHAT UI --------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi 👋 Ask me questions about your database."
        }
    ]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# -------------------- USER INPUT --------------------
user_input = st.chat_input("Ask a question about the database")

if user_input:
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    st.chat_message("user").write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Querying database..."):
            try:
                # IMPORTANT: invoke() returns STRING in LangChain 1.x
                answer = sql_chain.invoke(user_input)

                st.write(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as e:
                st.error(f"Error: {e}")

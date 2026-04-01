import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from configg import GROQ_API_KEY
from langchain_groq import ChatGroq

llm=ChatGroq(groq_api_key=GROQ_API_KEY,model_name="llama-3.3-70b-versatile")


def ask_llm(prompt):
    response=llm.invoke(prompt)

    return response.content


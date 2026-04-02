from langchain_huggingface import HuggingFaceEmbeddings  
from langchain_community.vectorstores import FAISS  
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VECTOR_PATH = os.path.join(BASE_DIR, "vector_db")
embed=HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")  
vector_db=FAISS.load_local(VECTOR_PATH,embed,allow_dangerous_deserialization=True)  

def rag_search_tool(question):
    if not vector_db:
        return "Error: Vector database not loaded. "
    docs=vector_db.similarity_search(question,k=2)
    return "\n".join([i.page_content for i in docs])

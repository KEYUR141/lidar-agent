from functools import lru_cache
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

path = Path(__file__).resolve().parents[3] / "data" / "pro_s2_manual.pdf"


@lru_cache(maxsize=1)
def get_vectorstore()->InMemoryVectorStore:
    docs = PyPDFLoader(str(path)).load()
    chunks = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        ).split_documents(docs)
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return InMemoryVectorStore.from_documents(chunks, embeddings)

def query_manual(question:str, k:int=3)->str:
    docs = get_vectorstore().similarity_search(question, k=k)
    return "\n\n---\n\n".join(doc.page_content for doc in docs)
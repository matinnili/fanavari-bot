from langchain_openai import OpenAIEmbeddings
from config import Configuration
from langchain_community.vectorstores.chroma import Chroma
from typing import List


embeddings=OpenAIEmbeddings(model=Configuration.EMBEDDING_MODEL.value,
                 api_key=Configuration.OPENAI_API_KEY.value)

def save_embeddings(collection_id : str,docs : List):

    vectordb=Chroma().from_documents(documents=docs,embedding=embeddings,
                                   collection_name=collection_id)
    return vectordb

def get_vectordb(collection_id : str):

    vector_db=Chroma(embedding_function=embeddings,collection_name=collection_id,persist_directory="chromadb")
    print(f"--------------------this is log for chroma length{vector_db.get()['documents']}")
    return vector_db
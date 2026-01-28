from rag.utils.chunking import chunker
from rag.utils.vectordb import save_embeddings
from rag.utils.chain import conversational_qa_chain
from rag.utils.vectordb import get_vectordb
import os

from langchain_community.document_loaders import (
    CSVLoader,
    Docx2txtLoader,
    PyMuPDFLoader,
    TextLoader,
    WebBaseLoader,
)
def save_document(text : str, chat_id:str):

    path=os.getcwd()
    file_path=os.path.join(path,"tmp.txt")
    if os.path.exists(file_path):
        os.remove(file_path)
    text=bytes(text,encoding="utf-8")
    with open("tmp.txt","wb") as f :
        f.write(text)
    docs=TextLoader(file_path=file_path,encoding="utf-8").load()
    print(docs)
    docs=chunker.split_documents(docs)
   
    vectordb=save_embeddings(chat_id,docs)
    return vectordb


async def get_response(chat_id : str, request : str,vectorstore):
    
    vectordb=vectorstore[chat_id]
    print(f"-----------------------this is vectorstore length {len(vectorstore.keys())}")
    retriever=vectordb.as_retriever(search_kwargs={"k":3})
    print(f"this is log for retriever{retriever}")
    response=await conversational_qa_chain(retriever=retriever,question=request,session_id=chat_id)
    return response
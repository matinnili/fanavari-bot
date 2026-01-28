from fastapi import APIRouter, HTTPException, Response, Depends, Query
from fastapi.security import OAuth2PasswordBearer
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError
import uuid
from typing import List 
import uuid
import pymongo
import sys
import datetime
sys.path.append("..")

#
from config import Configuration




from dto.generate_question import InitChat,ChatMetaData, QuestionArgs
from dto.chat import TopicResponse
from dto.person import AccessLevel
from dataaccess.user_repository import get_current_user
from rag.service.rag_service import save_document,get_response
from dto.rag import Message
from rag.dataaccess import save



router = APIRouter(prefix="/api/v1/employer/rag")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")
client =  motor.motor_asyncio.AsyncIOMotorClient('mongodb://root:Ehze84mshssD7ZzVtrwuDWbtBE4gc803@7ec7b8d7-df05-4a20-bb52-1f6894c253e6.hsvc.ir:30969/interview?authSource=admin&retryWrites=true&w=majority')
db=client["interview"]
global vectorstore

@router.post("/rag_init")
async def initial_rag(text : dict):
    text=text["text"]
    chat_id=str(uuid.uuid4())
    vectordb=save_document(text,chat_id)
    print(f"----------------------------------this is log for first vectordb{vectordb}")
    global vectorstore
    try :
        vectorstore[chat_id]=vectordb
        
    except Exception as e:
        vectorstore={}
        vectorstore[chat_id]=vectordb
        print(f"----------------------------------the vectorstore is {vectorstore}")
    return JSONResponse(status_code=200,content={"chat_id":chat_id})


@router.post("/save_message")
async def save_messages(message : dict):
        
    chat_id=message["chat_id"]
    request=message["message"]
    global vectorstore
    response=await get_response(chat_id,request,vectorstore=vectorstore)

    if response["answer"]:
        answer=response["answer"]
        if answer=="NONE":
            answer="متاسفانه در این زمینه اطلاعات کافی ندارم"
    
    else :
        return JSONResponse(status_code=200,content={"bot_message":"LLM عدم برقراری ارتباط با سرور"})


    print(f"------------------------------------------------this is llm response{response}")

    message=Message(request=request,response=answer,
                    chat_id=chat_id,time=datetime.datetime.now())
    
    insert_result=save(message)
    

    return JSONResponse(status_code=200,content={"bot_message":answer})

@router.post("/onet")
async def onet_chat(message : dict):

    question=message["question"]

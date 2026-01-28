from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables.history import RunnableWithMessageHistory

# from langchain_core.runnables import RunnablePassthrough
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

# from langchain.prompts import ChatPromptTemplate
from langchain.schema.runnable import RunnablePassthrough
from langchain_openai import ChatOpenAI

from  config import Configuration
from rag.utils.session_history import get_session_history
from config import Configuration
from prompts import CONVERSATIONAL_QA_ANSWER_PROMPT,CONDENSE_QUESTION_PROMPT,NONE_INFORMATION




# LLM Constant
LLM = ChatOpenAI(
    
    openai_api_key=Configuration.OPENAI_API_KEY.value,
    model=Configuration.LLM_MODEL.value,
)


async def conversational_qa_chain(retriever, question, session_id: str):

    contextualize_q_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", CONDENSE_QUESTION_PROMPT),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )

    history_aware_retriever = create_history_aware_retriever(
        LLM, retriever, contextualize_q_prompt
    )

    qa_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", CONVERSATIONAL_QA_ANSWER_PROMPT),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )

    question_answer_chain = create_stuff_documents_chain(LLM, qa_prompt)
    rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)

    conversational_rag_chain = RunnableWithMessageHistory(
        rag_chain,
        get_session_history,
        input_messages_key="input",
        history_messages_key="chat_history",
        output_messages_key="answer",
    )
    response=conversational_rag_chain.invoke({"input":question},config={"configurable":{"session_id":session_id}})
    return response
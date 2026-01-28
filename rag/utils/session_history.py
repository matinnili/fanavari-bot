from langchain_core.chat_history import BaseChatMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory

from rag.dataaccess import get_last_session_chat




def get_session_history(session_id: str) -> BaseChatMessageHistory:
    session_chat_history = ChatMessageHistory()
    
    last_message = get_last_session_chat(session_id)
    print(f"this is log for chat history{last_message}")
    if last_message:
        session_chat_history.add_user_message(last_message["request"])
        session_chat_history.add_ai_message(last_message["response"])

    return session_chat_history
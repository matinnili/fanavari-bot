from langchain_experimental.text_splitter import SemanticChunker
from langchain_openai import OpenAIEmbeddings
from config import Configuration

embeddings=OpenAIEmbeddings(model=Configuration.EMBEDDING_MODEL.value,
                 api_key=Configuration.OPENAI_API_KEY.value)


chunker=SemanticChunker(embeddings=embeddings)
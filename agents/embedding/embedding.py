import os
from langchain_community.embeddings import OpenAIEmbeddings
from dotenv import load_dotenv

load_dotenv()

def get_embedding_model():
    embedding_model = OpenAIEmbeddings(
        api_key= os.environ.get('OPENAI_KEY'),
        model='text-embedding-3-small'
    )

    return embedding_model
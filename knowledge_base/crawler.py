import os
from langchain_community.vectorstores import DistanceStrategy
from langchain_text_splitters import RecursiveCharacterTextSplitter, MarkdownHeaderTextSplitter
from langchain_community.vectorstores.faiss import FAISS

from agents.embedding.embedding import get_embedding_model

def main():
    knowledge = None
    knowledge_path = 'knowledge.md'

    with open(knowledge_path, 'r') as file:
        knowledge = file.read()

    if knowledge is None:
        print('Unable to read data, quiting')
        return
    
    headers_to_split = [
        ('#', 'Header 1'),
        ('##', 'Header 2'),
        ('###', 'Header 3')
    ]
    
    markdown_hd_splitter = MarkdownHeaderTextSplitter(headers_to_split).split_text(knowledge)

    chunk_size = 250
    chunk_overlap = 50

    recursive_text_split = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    ).split_documents(markdown_hd_splitter)

    embedding_model = get_embedding_model()

    db = FAISS.from_documents(
        documents=recursive_text_split,
        embedding=embedding_model,
        distance_strategy=DistanceStrategy.COSINE
    )

    db.save_local(
        folder_path='faiss',
        index_name='knowledge_docs'
    )


    

if __name__ == '__main__':
    main()
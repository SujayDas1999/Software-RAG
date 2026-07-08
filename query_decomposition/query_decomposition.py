from openai import OpenAI
from sentence_transformers import (
    SentenceTransformer,
    CrossEncoder
)
from scipy.special import expit
import faiss
import numpy as np
import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.environ.get("OPENAI_KEY")
)

embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

documents = [

    # Relevant
    "Redis supports semantic caching using vector search.",

    "LangChain provides memory abstractions for LLM applications.",

    "Semantic caching reduces LLM cost and latency.",

    "CrossEncoders improve retrieval precision using reranking.",

    "Query decomposition improves retrieval quality in RAG systems.",

    # Weakly related
    "Redis is an in-memory key value database.",

    "MongoDB is a NoSQL document database.",

    "Transformers are deep learning architectures.",

    # Irrelevant
    "Cats sleep for around 16 hours a day.",

    "The Eiffel Tower is located in Paris.",

    "Cricket is one of the most popular sports in India.",

    "Bananas are rich in potassium.",

    "Docker containers help package applications.",

    "Kubernetes manages container orchestration."
]

doc_embeddings = embedding_model.encode(
    documents,
    convert_to_numpy=True
)

dimension = doc_embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(doc_embeddings)

def decompose_query(query):

    prompt = f"""
    Break the following query into smaller searchable subqueries.

    Query:
    {query}

    Return one subquery per line.
    """

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    text = response.choices[0].message.content

    subqueries = [
        line.strip("- ").strip()
        for line in text.split("\n")
        if line.strip()
    ]

    return subqueries


def retrieve(subquery, top_k=3):

    query_embedding = embedding_model.encode(
        [subquery],
        convert_to_numpy=True
    )

    distances, indices = index.search(
        query_embedding,
        top_k
    )

    results = []

    for idx in indices[0]:

        results.append(
            documents[idx]
        )

    return results

def rerank(original_query, retrieved_docs):

    pairs = [
        (original_query, doc)
        for doc in retrieved_docs
    ]

    scores = reranker.predict(pairs)

    scores = expit(scores)

    ranked = sorted(
        zip(scores, retrieved_docs),
        reverse=True,
        key=lambda x: x[0]
    )

    return ranked

query = """
what is the capital of paris and what are bananas rich in ?
"""

# Step 1 - Query Decomposition
subqueries = decompose_query(query)

print("\nSUBQUERIES:\n")

for s in subqueries:
    print("-", s)

# Step 2 - Retrieval
all_docs = []

for subquery in subqueries:

    docs = retrieve(subquery)

    all_docs.extend(docs)

# Remove duplicates
all_docs = list(set(all_docs))

# Step 3 - Reranking
ranked_results = rerank(
    query,
    all_docs
)

# Step 4 - Final Results
print("\nFINAL RERANKED RESULTS:\n")

for score, doc in ranked_results:

    print(f"Score: {score:.4f}")
    print(doc)
    print()
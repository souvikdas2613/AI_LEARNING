from openai import OpenAI
from dotenv import load_dotenv
import os
import numpy as np
import faiss
from pathlib import Path
from sentence_transformers import CrossEncoder

# Same .env habit as FAISS_PROJECT (AI_LEARNING root + cwd)
load_dotenv(Path(__file__).resolve().parents[2] / ".env")
load_dotenv(override=True)

# Embedding model ≠ chat model
EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = os.getenv("OPENAI_MODEL") or os.getenv("MODEL_NAME")
CROSS_ENCODER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
SHORTLIST_K = 4
RERANK_K = 2

client = OpenAI()
reranker = CrossEncoder(CROSS_ENCODER_MODEL)


def load_documents():
    documents = {}
    folder = Path(__file__).resolve().parent / "knowledge"
    for file in folder.glob("*.txt"):
        documents[file.name] = file.read_text(
            encoding="utf-8"
        )
    return documents


def create_embedding(content):
    embedding1 = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=content,
    ).data[0].embedding
    return embedding1


def rerank(query, candidates, top_k=RERANK_K):
    """Score each (query, doc) pair; keep top_k by relevance logit."""
    if not candidates:
        return []
    pairs = [(query, item["text"]) for item in candidates]
    scores = reranker.predict(pairs)
    scored = []
    for i, item in enumerate(candidates):
        row = item.copy()
        row["rerank_score"] = float(scores[i])
        scored.append(row)
    scored.sort(key=lambda item: item["rerank_score"], reverse=True)
    return scored[:top_k]


def build_faiss_index(documents):
    """Embed each file once. Row i ↔ filenames[i] ↔ documents[filenames[i]]."""
    filenames = list(documents.keys())
    vectors = np.array(
        [create_embedding(documents[name]) for name in filenames],
        dtype="float32",
    )
    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)
    return index, filenames


documents = load_documents()
index, filenames = build_faiss_index(documents)


if __name__ == "__main__":
    print("\nTotal documentss you have in Knowledge Base:" + str(len(documents)) + "\n")
    print(f"\nFAISS index ready: {index.ntotal} vectors, dim={index.d}\n")

    while True:
        user_input = input("\nYou: ")

        if user_input.lower() in {"quit", "exit"}:
            print("\nAI: Goodbye!")
            break

        question_embedding = create_embedding(user_input)
        query_vector = np.array([question_embedding], dtype="float32")

        k = min(SHORTLIST_K, index.ntotal)
        distances, indices = index.search(query_vector, k)

        candidates = []

        print("\n" + "=" * 55)
        print("FAISS RETRIEVAL RESULTS")
        print("=" * 55)

        for rank, row in enumerate(indices[0]):
            name = filenames[row]
            l2 = float(distances[0][rank])

            print(f"Rank {rank + 1}: {name} | L2 distance: {l2:.4f}")

            candidates.append({
                "text": documents[name],
                "source": name,
                "l2_distance": l2,
            })

        faiss_winner = candidates[0]

        print("\nAPPROACH A: FAISS ONLY")
        print(f"Selected document: {faiss_winner['source']}")

        reranked_all = rerank(user_input, candidates, top_k=len(candidates))
        rerank_winner = reranked_all[0]

        print("\nAPPROACH B: FAISS + CROSS-ENCODER")
        for rank, item in enumerate(reranked_all, start=1):
            print(
                f"Rank {rank}: {item['source']} "
                f"| Relevance score: {item['rerank_score']:.4f}"
            )
        print(f"\nSelected document: {rerank_winner['source']}")

        print("\n" + "-" * 55)
        if faiss_winner["source"] != rerank_winner["source"]:
            print("RESULT: RANKING CHANGED!")
            print(f"FAISS selected: {faiss_winner['source']}")
            print(f"Cross-Encoder selected: {rerank_winner['source']}")
        else:
            print("RESULT: BOTH APPROACHES SELECTED THE SAME DOCUMENT.")
        print("-" * 55)

        RAG_DOC_CONTENT = rerank_winner["text"]

        prompt = (
            "Use ONLY the Context below to answer.\n"
            "If the context is not relevant, say 'I don't know.'\n\n"
            f"RAG_Context: {RAG_DOC_CONTENT}\n"
            f"USER_INPUT: {user_input}"
        )

        print("\nActual User Input:\n")
        print(prompt)
        print("\n")

        response = client.chat.completions.create(
            model=CHAT_MODEL,
            messages=[{"role": "user", "content": prompt}],
        )

        print("\nAI:", response.choices[0].message.content)
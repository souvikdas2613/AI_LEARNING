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
# 4 knowledge files → FAISS keeps 2 → cross-encoder keeps the best 1 for the prompt
SHORTLIST_K = 2
RERANK_K = 1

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
print(f"\n\nFAISS index ready: {index.ntotal} vectors, dim={index.d}")

print("\n\n" + "=" * 40)
print("  My AI Assistant (FAISS + re-rank)")
print("=" * 40 + "\n")

while True:
    user_input = input("\nYou : ")
    if user_input.lower() in {"quit", "exit"}:
        print("\nAI  : Goodbye! Have a great day.")
        break

    question_embedding = create_embedding(user_input)
    query = np.array([question_embedding], dtype="float32")
    k = min(SHORTLIST_K, index.ntotal)
    distances, indices = index.search(query, k=k)

    candidates = []
    print("\n1) FAISS shortlist (L2 — lower is closer):")
    for rank, row in enumerate(indices[0]):
        name = filenames[row]
        l2 = float(distances[0][rank])
        print(f"Rank {rank + 1}: {name}  (L2 distance: {l2:.4f})")
        candidates.append({
            "text": documents[name],
            "source": name,
            "l2_distance": l2,
        })

    print(f"\n2) Cross-encoder re-rank → keep top {RERANK_K}...")
    winners = rerank(user_input, candidates, top_k=RERANK_K)

    print("\n3) Winners after re-rank (go into the prompt):")
    for item in winners:
        print(f"- {item['source']}  rerank={item['rerank_score']:.3f}")

    RAG_DOC_CONTENT = "\n\n".join(item["text"] for item in winners)
    prompt = (
        "Use ONLY the Context below to answer.\n"
        "If the user typed a topic or keyword (not a full question), briefly explain what it is using the Context.\n"
        "If the Context truly has nothing relevant, say 'I don't know.'\n\n"
        f"RAG_Context: {RAG_DOC_CONTENT}\n\n"
        f"USER_INPUT: {user_input}"
    )

    print(f"\n\nAI_ASSISTANT_PROMPT: {prompt}")

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    print("\nAI :", response.choices[0].message.content)

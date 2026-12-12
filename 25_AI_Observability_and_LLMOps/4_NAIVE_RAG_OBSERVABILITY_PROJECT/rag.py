from openai import OpenAI
from dotenv import load_dotenv
from langfuse import get_client, observe
import os
import numpy as np
from pathlib import Path

load_dotenv(override=True)
openai_api_key = os.getenv("OPENAI_API_KEY")

# Embedding model ≠ chat model

EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = os.getenv("MODEL_NAME")
client = OpenAI()
langfuse = get_client()

@observe(name="cosine_similarity")
def cosine_similarity(vector1, vector2):
    print ("Observability: cosine_similarity")
    v1 = np.array(vector1)
    v2 = np.array(vector2)
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))


@observe(name="load-documents")
def load_documents():
    print ("Observability: load-documents")
    documents = {}
    folder = Path("knowledge")
    for file in folder.glob("*.txt"):
        documents[file.name] = file.read_text(
            encoding="utf-8"
        )
    return documents

@observe(name="embedding-for-documents")
def create_embedding(content):
    print ("Observability: embedding-for-documents")
    embedding1 = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=content,
    ).data[0].embedding
    return embedding1


@observe(name="query-embedding")
def embed_user_question(text):
    print ("Observability: query-embedding")
    embedding = create_embedding(text)
    langfuse.update_current_span(
        metadata={"embedding_model": EMBEDDING_MODEL},
    )
    return embedding


@observe(name="document-retrieval")
def retrieve_best_document(question_embedding, document_embeddings):
    print ("Observability: document-retrieval")
    best_score = -1
    best_document = None
    scores = {}

    for filename, embedding in document_embeddings.items():
        score = cosine_similarity(question_embedding, embedding)
        scores[filename] = float(score)
        print(f"Score for {filename}: {score}")
        if score > best_score:
            best_score = score
            best_document = filename

    print(f"Best document: {best_document}")
    langfuse.update_current_span(
        output={
            "best_document": best_document,
            "best_score": float(best_score),
            "scores": scores,
        },
    )
    return best_document


@observe(name="generate-answer", as_type="generation")
def generate_answer(prompt):
    print ("Observability: generate-answer")
    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    answer = response.choices[0].message.content
    usage = response.usage
    langfuse.update_current_generation(
        model=CHAT_MODEL,
        input={"prompt": prompt},
        output=answer,
        usage_details={
            "input_tokens": usage.prompt_tokens,
            "output_tokens": usage.completion_tokens,
            "total_tokens": usage.total_tokens,
        },
    )
    return answer


@observe(name="naive-rag-query")
def answer_one_question(user_input):
    print ("Observability: naive-rag-query")
    question_embedding = embed_user_question(user_input)
    best_document = retrieve_best_document(question_embedding, document_embeddings)

    rag_doc_content = documents[best_document]
    print(f"\nRAG_DOC_CONTENT: {rag_doc_content}")

    prompt = (
        "Use ONLY the Context below to answer.\n"
        "If the user typed a topic or keyword (not a full question), briefly explain what it is using the Context.\n"
        "If the Context truly has nothing relevant, say 'I don't know.'\n\n"
        f"RAG_Context: {rag_doc_content}\n\nUSER_INPUT: {user_input}"
    )
    print(f"\n\nAI_ASSISTANT_PROMPT: {prompt}")

    return generate_answer(prompt)


documents = load_documents()

document_embeddings = {}

for filename, content in documents.items():
    document_embeddings[filename] = create_embedding(content)

print("=" * 40)
print("      My AI Assistant")
print("=" * 40)

while True:
    user_input = input("\nYou : ")
    if user_input.lower() == "quit":
        print("\nAI  : Goodbye! Have a great day.")
        langfuse.flush()
        break

    answer = answer_one_question(user_input)
    print("\nAI :", answer)
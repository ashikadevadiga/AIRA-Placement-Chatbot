import json
import re
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

with open("knowledge_base.json", "r", encoding="utf-8-sig") as file:
    data = json.load(file)

documents = []

for category in data.values():
    for item in category:
        documents.append({
            "search_text": item["question"],
            "answer": item["answer"]
        })

try:
    with open("website_data.txt", "r", encoding="utf-8") as file:
        website_text = file.read()

    website_text = re.sub(r"\s+", " ", website_text).strip()

    chunk_size = 600
    overlap = 100

    for start in range(0, len(website_text), chunk_size - overlap):
        chunk = website_text[start:start + chunk_size]

        if len(chunk) >= 100:
            documents.append({
                "search_text": chunk,
                "answer": chunk
            })

except FileNotFoundError:
    print("Website data not found. Using FAQ knowledge only.")

search_texts = [item["search_text"] for item in documents]
answers = [item["answer"] for item in documents]

document_embeddings = model.encode(search_texts)

def retrieve_answer(user_question):
    user_embedding = model.encode([user_question])

    scores = cosine_similarity(
        user_embedding, document_embeddings
    )[0]

    best_index = scores.argmax()

    if scores[best_index] >= 0.40:
        return answers[best_index]

    return None

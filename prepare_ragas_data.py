import json
from bs4 import BeautifulSoup

def clean_html(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)

# контексты по interaction_id
contexts_by_id = {}
with open("crag_subsample.jsonl", encoding="utf-8") as f:
    for line in f:
        row = json.loads(line)
        texts = [clean_html(p["page_result"]) for p in row["search_results"][:5]]
        contexts_by_id[row["interaction_id"]] = texts

# собираем финальный датасет
data = []
with open("results_anythingllm.jsonl", encoding="utf-8") as f:
    for line in f:
        r = json.loads(line)
        data.append({
            "question": r["query"],
            "answer": r["model_answer"] or "",
            "contexts": contexts_by_id.get(r["interaction_id"], []),
            "ground_truth": str(r["gold_answer"]),
        })

with open("ragas_input.jsonl", "w", encoding="utf-8") as f:
    for d in data:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")

print(f"Собрано {len(data)} записей")
print("Пример первой записи:")
print(json.dumps(data[0], ensure_ascii=False, indent=2)[:800])
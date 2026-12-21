import json, os, time, requests, tempfile
from bs4 import BeautifulSoup
from dotenv import load_dotenv
load_dotenv()




BASE = "http://localhost:3001/api/v1"
API_KEY = os.getenv("ANYTHINGLLM_API_KEY")
SLUG = "moya-rabochaya-oblast"
HEADERS = {"Authorization": f"Bearer {API_KEY}"}
OUT_FILE = "results_anythingllm.jsonl"

def clean_html(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)

def upload(text, name):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        tf.write(text)
        path = tf.name
    with open(path, "rb") as fh:
        r = requests.post(f"{BASE}/document/upload", headers=HEADERS,
                           files={"file": (name, fh, "text/plain")},
                           data={"addToWorkspaces": SLUG})
    os.remove(path)
    return r.json()["documents"][0]["location"]

def remove_fully(locations):
    if not locations:
        return
    requests.post(f"{BASE}/workspace/{SLUG}/update-embeddings",
                  headers=HEADERS, json={"deletes": locations})
    requests.delete(f"{BASE}/system/remove-documents",
                     headers=HEADERS, json={"names": locations})

def ask(q):
    r = requests.post(f"{BASE}/workspace/{SLUG}/chat", headers=HEADERS,
                       json={"message": q, "mode": "query"})
    return r.json()

done_ids = set()
if os.path.exists(OUT_FILE):
    with open(OUT_FILE, encoding="utf-8") as f:
        for line in f:
            done_ids.add(json.loads(line)["interaction_id"])

with open("crag_subsample.jsonl", encoding="utf-8") as f:
    rows = [json.loads(l) for l in f]

with open(OUT_FILE, "a", encoding="utf-8") as out:
    for i, row in enumerate(rows):
        if row["interaction_id"] in done_ids:
            continue
        locations = []
        for j, page in enumerate(row["search_results"][:5]):
            text = clean_html(page["page_result"])
            if text.strip():
                locations.append(upload(text, f"q{i}_doc{j}.txt"))

        answer = ask(row["query"])

        out.write(json.dumps({
            "interaction_id": row["interaction_id"],
            "domain": row["domain"],
            "query": row["query"],
            "gold_answer": row["answer"],
            "model_answer": answer.get("textResponse"),
        }, ensure_ascii=False) + "\n")
        out.flush()

        remove_fully(locations)
        print(f"{i+1}/{len(rows)} — домен {row['domain']} — готово")
        time.sleep(1)

print("Готово!")
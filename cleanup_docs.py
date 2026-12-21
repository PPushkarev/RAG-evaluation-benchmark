import os
from dotenv import load_dotenv
load_dotenv()

BASE = "http://localhost:3001/api/v1"
API_KEY = os.getenv("ANYTHINGLLM_API_KEY")

r = requests.get(f"{BASE}/documents", headers=HEADERS)
docs = r.json()

# соберём все пути документов, которые относятся к нашим q*_doc* файлам
names = []
def walk(node):
    if isinstance(node, dict):
        if "name" in node and ("q" in node.get("name", "") and "_doc" in node.get("name", "")):
            names.append(node.get("location", node.get("name")))
        for v in node.values():
            walk(v)
    elif isinstance(node, list):
        for item in node:
            walk(item)

walk(docs)
print(f"Найдено {len(names)} документов для удаления")

if names:
    resp = requests.delete(f"{BASE}/system/remove-documents", headers=HEADERS, json={"names": names})
    print("Статус удаления:", resp.status_code, resp.text[:300])
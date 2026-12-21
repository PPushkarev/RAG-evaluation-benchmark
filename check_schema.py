import json

with open("crag_subsample.jsonl", encoding="utf-8") as f:
    row = json.loads(f.readline())

page = row["search_results"][0]
print("Длина page_snippet:", len(page["page_snippet"]))
print("Длина page_result:", len(page["page_result"]))
print("Начало page_result:", page["page_result"][:300])
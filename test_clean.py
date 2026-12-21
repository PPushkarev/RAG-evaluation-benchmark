import json
from bs4 import BeautifulSoup

with open("crag_subsample.jsonl", encoding="utf-8") as f:
    row = json.loads(f.readline())

html = row["search_results"][0]["page_result"]

soup = BeautifulSoup(html, "html.parser")
for tag in soup(["script", "style", "nav", "header", "footer"]):
    tag.decompose()

text = soup.get_text(separator=" ", strip=True)

print("Длина до очистки:", len(html))
print("Длина после очистки:", len(text))
print("Пример текста:", text[:500])
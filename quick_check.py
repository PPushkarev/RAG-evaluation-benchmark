import json

with open("results_anythingllm.jsonl", encoding="utf-8") as f:
    rows = [json.loads(l) for l in f]

matches = 0
for r in rows:
    gold = str(r["gold_answer"]).lower()
    answer = str(r["model_answer"] or "").lower()
    # грубая проверка: пересекаются ли хоть какие-то слова из эталона с ответом
    gold_words = set(gold.split())
    answer_words = set(answer.split())
    overlap = len(gold_words & answer_words) / max(len(gold_words), 1)
    if overlap > 0.3:
        matches += 1

print(f"Примерно похожих ответов: {matches} из {len(rows)} ({matches/len(rows)*100:.1f}%)")
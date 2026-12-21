import json

data = []
with open("results_haystack_200.jsonl", encoding="utf-8") as f:
    for line in f:
        r = json.loads(line)
        data.append({
            "question": r["query"],
            "answer": r["model_answer"] or "",
            "contexts": r["retrieved_contexts"],
            "ground_truth": r["gold_answer"],
        })

with open("ragas_input_haystack.jsonl", "w", encoding="utf-8") as f:
    for d in data:
        f.write(json.dumps(d, ensure_ascii=False) + "\n")

print(f"Собрано {len(data)} записей")
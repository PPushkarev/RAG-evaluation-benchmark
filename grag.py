import requests
import bz2
import json
from collections import defaultdict

url = "https://github.com/facebookresearch/CRAG/raw/refs/heads/main/data/crag_task_1_and_2_dev_v4.jsonl.bz2"

TARGET_PER_DOMAIN = 40  # 5 доменов * 40 = 200 вопросов в выборке

samples = defaultdict(list)
decompressor = bz2.BZ2Decompressor()
buffer = ""

with requests.get(url, stream=True) as r:
    r.raise_for_status()
    for chunk in r.iter_content(chunk_size=65536):
        if not chunk:
            continue
        data = decompressor.decompress(chunk)
        if not data:
            continue
        buffer += data.decode("utf-8", errors="ignore")
        while "\n" in buffer:
            line, buffer = buffer.split("\n", 1)
            if not line.strip():
                continue
            row = json.loads(line)
            domain = row["domain"]
            if len(samples[domain]) < TARGET_PER_DOMAIN:
                samples[domain].append(row)

with open("crag_subsample.jsonl", "w", encoding="utf-8") as f:
    for domain, rows in samples.items():
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

for d, rows in samples.items():
    print(d, len(rows))
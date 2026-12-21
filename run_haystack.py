import json
from bs4 import BeautifulSoup
from dotenv import load_dotenv
load_dotenv()
from haystack.document_stores.types import DuplicatePolicy
from haystack import Document, Pipeline
from haystack.document_stores.in_memory import InMemoryDocumentStore
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.components.preprocessors import DocumentSplitter
from haystack.dataclasses import ChatMessage


def clean_html(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    text = soup.get_text(separator=" ", strip=True)
    try:
        text = text.encode("latin-1", errors="ignore").decode("utf-8", errors="ignore")
    except Exception:
        pass
    return text


def answer_question(query, pages, generator, splitter):
    doc_store = InMemoryDocumentStore()
    raw_docs = [Document(content=clean_html(p["page_result"])) for p in pages[:5]]

    split_docs = splitter.run(documents=raw_docs)["documents"]
    doc_store.write_documents(split_docs, policy=DuplicatePolicy.OVERWRITE)

    retriever = InMemoryBM25Retriever(document_store=doc_store, top_k=5)
    retrieved = retriever.run(query=query)["documents"]
    retrieved_texts = [d.content for d in retrieved]

    context_text = "\n\n".join(retrieved_texts)
    prompt = f"Answer the question based on the context below.\nContext: {context_text}\nQuestion: {query}\nAnswer:"

    result = generator.run(messages=[ChatMessage.from_user(prompt)])
    answer = result["replies"][0].text

    return answer, retrieved_texts


def main():
    generator = OpenAIChatGenerator(model="gpt-4o-mini")
    splitter = DocumentSplitter(split_by="word", split_length=200, split_overlap=20)

    rows = []
    with open("crag_subsample.jsonl", encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))

    results = []
    for i, row in enumerate(rows):
        print(f"[{i+1}/{len(rows)}] {row['query'][:60]}...")
        answer, contexts = answer_question(row["query"], row["search_results"], generator, splitter)
        results.append({
            "interaction_id": row["interaction_id"],
            "domain": row.get("domain"),
            "query": row["query"],
            "gold_answer": str(row["answer"]),
            "model_answer": answer,
            "retrieved_contexts": contexts,
        })

    with open("results_haystack_200.jsonl", "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("Готово, сохранено в results_haystack_200.jsonl")


if __name__ == "__main__":
    main()
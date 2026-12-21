import os
from dotenv import load_dotenv
load_dotenv()

from haystack import Document
from haystack.document_stores.in_memory import InMemoryDocumentStore
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.dataclasses import ChatMessage

doc_store = InMemoryDocumentStore()
doc_store.write_documents([
    Document(content="Steve Nash made 1685 three-pointers in his career, playing for the Phoenix Suns and Dallas Mavericks.")
])

retriever = InMemoryBM25Retriever(document_store=doc_store)
generator = OpenAIChatGenerator(model="gpt-4o-mini")

question = "How many three-pointers did Steve Nash make in his career?"

retrieved = retriever.run(query=question)
context_text = "\n".join(doc.content for doc in retrieved["documents"])

prompt = f"Answer the question based on the context below.\nContext: {context_text}\nQuestion: {question}\nAnswer:"

result = generator.run(messages=[ChatMessage.from_user(prompt)])
print(result["replies"][0].text)
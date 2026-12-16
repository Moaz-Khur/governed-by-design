"""
Retrieval-augmented generation over an approved knowledge base.
Reference: Implementation & Operations, IMP-13 (RAG Implementation)

- reciprocal_rank_fusion(): merges ranked lists from vector and keyword
  search. Pure function, no dependencies.
- RAGService: Chroma vector store via langchain-chroma, chunking via
  langchain-text-splitters, answer generation via the LLMGateway (so every
  model call is logged and traced in one place). Requires requirements-ml.txt
  and an embeddings model.

Every answer carries its sources so a reviewer can check what the model saw.
"""

from __future__ import annotations

from collections.abc import Hashable, Sequence
from typing import Any

import structlog
from prometheus_client import Counter

log = structlog.get_logger()

RAG_QUERIES = Counter("rag_queries_total", "RAG queries", ["status"])

RAG_PROMPT = """Answer using only the context below. If the context does not
contain the answer, say you do not have enough information. Cite the source
ids you used in square brackets.

Context:
{context}

Question: {question}"""


def reciprocal_rank_fusion(
    ranked_lists: Sequence[Sequence[Hashable]],
    weights: Sequence[float] | None = None,
    k: int = 60,
) -> list[tuple[Hashable, float]]:
    """
    Merge ranked lists of document ids. score(d) = sum_i w_i / (k + rank_i(d)).
    k=60 is the constant used by Cormack, Clarke and Buettcher (SIGIR 2009).
    """
    weights = weights or [1.0] * len(ranked_lists)
    scores: dict[Hashable, float] = {}
    for weight, ranking in zip(weights, ranked_lists, strict=False):
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + weight / (k + rank)
    return sorted(scores.items(), key=lambda kv: kv[1], reverse=True)


class RAGService:
    def __init__(
        self,
        llm_gateway: Any,
        embeddings: Any,
        persist_directory: str = "./chroma_db",
        collection_name: str = "knowledge_base",
        chunk_size: int = 1000,
        chunk_overlap: int = 150,
    ):
        """
        Args:
            llm_gateway: agents.llm_gateway.LLMGateway
            embeddings: a LangChain Embeddings object. Where the embedding model
                runs matters for data residency (config/jurisdictions/*.yaml).
        """
        from langchain_chroma import Chroma
        from langchain_text_splitters import RecursiveCharacterTextSplitter

        self.llm = llm_gateway
        self.store = Chroma(
            collection_name=collection_name,
            embedding_function=embeddings,
            persist_directory=persist_directory,
        )
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)

    def ingest(self, documents: list[dict[str, Any]]) -> int:
        """documents: [{"content": str, "metadata": {"source_id": ..., "approved": True, ...}}]"""
        texts = [d["content"] for d in documents]
        metadatas = [d.get("metadata", {}) for d in documents]
        chunks = self.splitter.create_documents(texts, metadatas=metadatas)
        self.store.add_documents(chunks)
        return len(chunks)

    async def query(self, query: str, top_k: int = 5, filter_metadata: dict | None = None) -> dict:
        hits = self.store.similarity_search_with_relevance_scores(query, k=top_k, filter=filter_metadata)
        if not hits:
            RAG_QUERIES.labels(status="no_results").inc()
            return {"answer": "I don't have enough information to answer that.", "sources": [], "confidence": 0.0}

        context = "\n\n".join(
            f"[{doc.metadata.get('source_id', i)}] {doc.page_content}" for i, (doc, _) in enumerate(hits)
        )
        result = await self.llm.complete(RAG_PROMPT.format(context=context, question=query), temperature=0)
        RAG_QUERIES.labels(status="success").inc()
        scores = [max(0.0, min(1.0, s)) for _, s in hits]
        return {
            "answer": result["content"],
            "sources": [
                {"source_id": d.metadata.get("source_id"), "excerpt": d.page_content[:200], "score": s}
                for (d, _), s in zip(hits, scores, strict=False)
            ],
            # Mean retrieval relevance: a retrieval signal, not a measure of answer correctness.
            "confidence": round(sum(scores) / len(scores), 4),
        }

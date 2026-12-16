package com.bank.agent.rag;

import dev.langchain4j.data.document.Document;
import dev.langchain4j.data.document.Metadata;
import dev.langchain4j.data.document.splitter.DocumentSplitters;
import dev.langchain4j.data.embedding.Embedding;
import dev.langchain4j.data.segment.TextSegment;
import dev.langchain4j.model.embedding.EmbeddingModel;
import dev.langchain4j.model.openai.OpenAiEmbeddingModel;
import dev.langchain4j.store.embedding.EmbeddingMatch;
import dev.langchain4j.store.embedding.EmbeddingSearchRequest;
import dev.langchain4j.store.embedding.EmbeddingStore;
import dev.langchain4j.store.embedding.pgvector.PgVectorEmbeddingStore;
import org.postgresql.ds.PGSimpleDataSource;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;

/**
 * Retrieval over pgvector with LangChain4j 1.x.
 * Reference: Implementation & Operations, IMP-13 (RAG Implementation)
 *
 * Off by default (rag.enabled=false). Needs PostgreSQL with the pgvector
 * extension and an embedding model; the OpenAI embedding model used here
 * sends text to the provider, which matters for data residency (IMP-9).
 */
@Service
@ConditionalOnProperty(prefix = "rag", name = "enabled", havingValue = "true")
public class RAGService {

    private final EmbeddingModel embeddingModel;
    private final EmbeddingStore<TextSegment> store;
    private final double minScore;

    public RAGService(
        @Value("${rag.jdbc-url}") String jdbcUrl,
        @Value("${rag.username}") String username,
        @Value("${rag.password}") String password,
        @Value("${rag.embedding-model:text-embedding-3-small}") String embeddingModelName,
        @Value("${rag.embedding-api-key:${llm.api-key:}}") String apiKey,
        @Value("${rag.min-score:0.7}") double minScore
    ) {
        this.embeddingModel = OpenAiEmbeddingModel.builder().apiKey(apiKey).modelName(embeddingModelName).build();
        PGSimpleDataSource dataSource = new PGSimpleDataSource();
        dataSource.setUrl(jdbcUrl);
        dataSource.setUser(username);
        dataSource.setPassword(password);
        this.store = PgVectorEmbeddingStore.datasourceBuilder()
            .datasource(dataSource)
            .table("embeddings")
            .dimension(embeddingModel.dimension())
            .createTable(true)
            .build();
        this.minScore = minScore;
    }

    public int ingest(String content, Map<String, Object> metadata) {
        Document document = Document.from(content, Metadata.from(metadata));
        List<TextSegment> segments = DocumentSplitters.recursive(500, 50).split(document);
        List<Embedding> embeddings = embeddingModel.embedAll(segments).content();
        store.addAll(embeddings, segments);
        return segments.size();
    }

    public QueryResult query(String text, int topK) {
        Embedding query = embeddingModel.embed(text).content();
        List<EmbeddingMatch<TextSegment>> matches = store.search(EmbeddingSearchRequest.builder()
                .queryEmbedding(query)
                .maxResults(topK)
                .minScore(minScore)
                .build())
            .matches();
        List<RetrievedDocument> docs = matches.stream()
            .map(m -> new RetrievedDocument(m.embedded().text(), m.embedded().metadata().toMap(), m.score()))
            .toList();
        return new QueryResult(docs);
    }

    public record RetrievedDocument(String content, Map<String, Object> metadata, double score) {}

    public record QueryResult(List<RetrievedDocument> documents) {}
}

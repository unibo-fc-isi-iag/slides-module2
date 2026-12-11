+++
title = "Retrieval-Augmented Generation — Questions"
[build]
render = "never"
list = "never"
+++

# Retrieval-Augmented Generation — Questions

Answer in your own words, motivating your conclusions and using examples where useful. Questions asking whether something is possible or desirable require more than a yes/no answer. Implementation questions can be answered with an explanation or pseudocode unless executable code is explicitly requested.

Labels identify the primary learning target: **notions** (knowledge), **reasoning** (drawing conclusions), or **know-how** (applying knowledge). **Theoretical** questions are independent of particular technologies; **practical** questions concern their use. Practical answers should identify the technology used, without requiring memorisation of API signatures or product specifications.

## Memory and retrieval

1. **[notions; theoretical]** What kinds of memory can an LLM-based agent use? Distinguish knowledge in model weights from working, episodic, semantic, and procedural memory, and explain where retrieval fits.

2. **[notions; theoretical]** How does retrieval-augmented generation work? Distinguish preparing the knowledge base from answering a question, and explain which components need an LLM.

3. **[notions; theoretical]** How do embeddings support semantic search? Compare cosine similarity, dot product, and Euclidean distance, including the role of vector normalisation.

4. **[reasoning; theoretical]** Does a high embedding similarity mean that a document answers a question correctly? Discuss paraphrases, negation, and the interpretation of scores across different models.

5. **[know-how; practical]** How would you connect an embedding model to a retrieval system? What would you check about document and query encoding, and what would need to change if you replaced the embedding model?

## Building the index

6. **[reasoning; theoretical]** What must a vector store store and support? Compare exact and approximate nearest-neighbour search, and explain whether exact search guarantees that the retrieved documents are relevant.

7. **[know-how; practical]** How would you implement vector search with SQLite, with and without a vector extension such as `sqlite-vec`? Explain what the extension changes and what limitations would remain as the corpus grows.

8. **[know-how; theoretical]** How would you choose a chunking strategy for a document collection? Discuss chunk size, overlap, document structure, and ways to preserve the context needed to understand each chunk.

9. **[know-how; practical]** How would you prepare a collection of PDFs for retrieval? Explain how you would detect problems caused by repeated page elements, tables, diagrams, or text-extraction errors before indexing them.

10. **[reasoning; theoretical]** What metadata should accompany a chunk, and why? Explain how filtering before or after nearest-neighbour search changes the results and the enforcement of access restrictions.

11. **[know-how; theoretical]** How would you keep a retrieval index consistent with a changing document collection? Address additions, revisions, deletions, and interrupted updates without rebuilding everything unnecessarily.

## Retrieving evidence and producing answers

12. **[reasoning; theoretical]** When do keyword search and semantic search fail in different ways? Explain how hybrid search combines them and why fusing ranks can be preferable to adding their raw scores.

13. **[know-how; theoretical]** A retriever returns several similar passages but misses the evidence needed to answer the question. How would you decide whether to change k, rerank, rewrite the query, or encourage more diverse results?

14. **[know-how; practical]** How would you build a RAG pipeline with LangChain? Explain the roles of documents, loaders, splitters, embeddings, vector stores, and retrievers, and what you would recheck when replacing a component.

15. **[reasoning; theoretical]** When is agentic RAG preferable to a fixed retrieval-and-generation pipeline? Discuss questions requiring several searches and the consequences of letting the model decide when and what to retrieve.

16. **[know-how; theoretical]** How would you make a document-based assistant cite its evidence and abstain when evidence is insufficient? Explain what can be checked about a citation mechanically and what requires checking its meaning.

## Evaluation and security

17. **[know-how; theoretical]** How would you construct a gold set and compare retrieval strategies? Explain what precision@k, recall@k, and MRR measure, and what aggregate scores might hide.

18. **[reasoning; theoretical]** How would you distinguish a retrieval failure from a generation failure? Can an answer be faithful to the retrieved material yet irrelevant, incomplete, or false?

19. **[know-how; theoretical]** How would you protect a shared RAG system against unauthorised disclosure and poisoned documents? Discuss where permissions must be enforced and whether storing embeddings instead of text removes privacy concerns.

20. **[reasoning; practical]** What additional responsibilities arise when an agent can write persistent memories as well as retrieve documents? Using a memory store or service as an example, explain how you would handle provenance, stale information, deletion, and malicious memories carried into later sessions.

## Choosing a technique

21. **[reasoning; theoretical]** When would you use RAG rather than put all the documents in the prompt, use a live-data tool, or fine-tune a model? What evidence would justify the added retrieval infrastructure?

## Scope and coverage

| Topic | Questions |
|---|---|
| Parametric memory, context as working memory, episodic/semantic/procedural memory, focus | 1 |
| RAG indexing, retrieval, prompt augmentation, generation | 2, 14 |
| RAG versus long context, prompting, tools and fine-tuning; adding complexity based on need | 21 |
| Embeddings, semantic search, cosine/dot product/L2, normalisation | 3 |
| Relative similarity scores, negation, relevance, model dependence, limits of visual projections | 3, 4 |
| Embedding APIs and local libraries, batching, dimensions, query/document prefixes, model compatibility | 5 |
| Vector-store records, CRUD, KNN, metadata filters, exact versus ANN search | 6, 10 |
| In-memory libraries, database extensions, dedicated stores; choosing suitable infrastructure | 6, 7, 21 |
| SQLite from scratch versus sqlite-vec, serialisation, SQL KNN, extension loading, performance and concurrency | 7 |
| Fixed, recursive, structural and semantic chunking; overlap; contextual enrichment | 8 |
| PDF ingestion, repeated headers, empty pages, lossy extraction, layout-aware and image-based alternatives | 9 |
| Source/page/section identifiers, citations, validity, ownership, pre/post-filtering | 10, 16, 19 |
| Incremental indexing, digests, verified downloads, transactions, corpus versions, deletion | 5, 11 |
| Lexical/BM25 versus dense search, hybrid search, reciprocal rank fusion | 12 |
| Top-k, reranking, query rewriting, sub-questions, hypothetical answers, diversity | 13 |
| LangChain abstractions, database adapters, retriever composition, store-specific capabilities | 14 |
| Retrieval as a tool, agent-generated queries, multi-hop questions, empty results, stopping limits | 15 |
| Labelled context, structured answers, abstention, citation IDs, URLs built from metadata | 16 |
| Gold questions and relevant chunks, human review of synthetic questions, version-pinned evidence | 17 |
| Precision@k, recall@k, MRR, per-case misses, regression comparisons | 17 |
| Separate retrieval/generation evaluation, faithfulness, answer relevance, contextual recall, LLM judges | 18 |
| Corpus poisoning, indirect injection, delimiters, retrieval-time access control, query/result logs | 19 |
| Embedding privacy, remote embedding/storage services, sensitive derived data | 5, 19 |
| Writable memory technologies, provenance, staleness, forgetting, cross-session memory poisoning | 20 |
| Exercise: maintained PDF corpus, filtered search, grounded answers, verifiable citations, evaluation | 9–11, 14, 16–19 |

The coverage guide identifies areas to consider when studying; it is not a required answer outline. Evaluation questions apply the methods of the preceding validation lecture specifically to retrieval and grounded generation. Examples may use any suitable document collection.

The following topics are reserved for their dedicated lectures:

| Deferred topic | Lecture |
|---|---|
| Packaging and loading procedural knowledge as skills, skill lifecycle and testing | Agentic Skills |
| Durable workflow state, orchestration patterns, multi-agent systems | Workflows and Agent Orchestration |
| Broader technology-selection trade-offs, model licensing, deployment economics and regulation | AI Governance 101 |

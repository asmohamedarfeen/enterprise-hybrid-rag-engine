# Automated RAG Retrieval & Evaluation Benchmark

| Retrieval Pipeline Mode | Recall@5 | MRR@5 | Refusal Accuracy | P50 Latency (ms) | P95 Latency (ms) | Cost / 1k Queries |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Dense Vector Search Only (Baseline)** | 47.5% | 0.475 | 100.0% | 14.0ms | 34.8ms | $0.00 |
| **2. BM25 Keyword Search Only (Lexical)** | 50.0% | 0.500 | 60.0% | 8.8ms | 9.6ms | $0.00 |
| **3. Hybrid (Dense + BM25 RRF)** | 52.5% | 0.525 | 0.0% | 14.9ms | 17.6ms | $0.00 |
| **4. Production (Hybrid + Cross-Encoder Reranker)** | 47.5% | 0.475 | 100.0% | 20.3ms | 58.7ms | $0.00 |

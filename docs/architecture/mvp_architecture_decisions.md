# PromptOps AI — MVP Architecture & Technology Decisions

**Status:** Working baseline for January 2027 MVP  
**Last updated:** 1 January 2027

> The choices below are the agreed working direction from our architecture discussions. They are a working baseline, not all production-validated. Items in "Validation before production" should be tested before becoming irreversible commitments.

## 1. Product Direction and MVP Boundary

PromptOps AI is a domain-agnostic platform for prompt governance, evaluation and observability. The initial implementation is RAG-first, but the long-term platform should not be limited to RAG applications.

The January MVP will use **one reference RAG application** to validate the platform capabilities.

### MVP Capabilities

- Prompt registration, versioning and retrieval.
- A working reference RAG execution pipeline.
- Document ingestion, parsing, chunking, indexing and retrieval.
- Configurable model invocation.
- Offline, online and regression evaluation.
- Retrieval and answer-quality evaluation.
- Execution tracing and operational observability.
- Evidence-based regression and diagnostic workflows.
- Engineer-initiated prompt improvement and candidate evaluation.
- Basic deterministic governance and human approval.

### Deferred

- Multiple independently configurable reference RAG applications.
- Advanced hybrid retrieval and reranking; multimodal RAG.
- Broad support for every LLM application architecture.
- Autonomous promotion or deployment by agents.
- Full implementation of every agent in the long-term catalogue.
- MCP integration unless separately prioritized.
- CoreFlow AI integration.
- Detailed production infrastructure sizing and cost optimization.

## 2. Proposed Technology Stack

| Area | MVP Direction | Responsibility |
|---|---|---|
| Backend API | FastAPI | Platform APIs and request handling |
| Document parsing | Docling | Extract document content and structure |
| RAG framework | LlamaIndex | Ingestion abstractions, transformations, indexing and retrieval |
| Vector database | Qdrant | Vector storage, similarity search and metadata filtering |
| Local embeddings | BGE-base-en-v1.5 | Local embedding generation |
| Managed embeddings | OpenAI text-embedding-3-small | Managed embedding generation |
| LLM providers | OpenAI and Anthropic | Managed generation and evaluation models |
| Agent orchestration | LangGraph | Stateful, conditional agent workflows |
| Background processing | Celery + Redis | Asynchronous and long-running tasks |
| Metadata/business database | PostgreSQL | Prompts, versions, evaluation results, policies and audit records |
| Observability instrumentation | OpenTelemetry | Vendor-neutral traces, metrics and logs |
| LLM observability | Langfuse | LLM traces and experiment visibility |
| Authentication | Amazon Cognito | User authentication and token management |
| Authorization | Application-level RBAC | Roles, permissions and resource access |
| File storage | Amazon S3 | Original documents and stored artifacts |
| Containerization | Docker | Consistent application packaging |
| Initial AWS deployment | ECS Fargate, RDS PostgreSQL, ElastiCache Redis | Managed application and data infrastructure |

**Architecture principle:** Keep provider and infrastructure integrations behind clear interfaces where practical. PromptOps should own its core business logic rather than delegate its product identity to third-party frameworks.

## 3. Document Ingestion and RAG Runtime

### Proposed Ingestion Flow

1. Accept and store the original document in S3.
2. Parse the document using Docling.
3. Preserve useful structure, including headings, page references and tables.
4. Apply collection-level chunking configuration.
5. Generate embeddings using the configured embedding provider.
6. Store vectors and retrieval metadata in Qdrant.
7. Persist document and ingestion metadata in PostgreSQL.

### Chunking

Use structure-aware chunking with configurable chunk size and overlap **per document collection**. Preserve source metadata such as document ID, page and heading where available. Start with sensible defaults and evaluate alternatives later.

### Retrieval

Initial retrieval uses vector similarity search with metadata filtering. Hybrid retrieval and reranking are deferred until baseline quality has been measured.

### RAG Execution

The reference RAG runtime resolves the selected prompt version, retrieves relevant chunks, assembles context, invokes the configured LLM, returns the answer and emits trace events. Retrieval, prompt version, model usage, latency and errors should be observable.

## 4. Embedding and LLM Provider Strategy

### Embeddings

Implement a common embedding-provider interface.

Initial candidates:

- Local: `BAAI/bge-base-en-v1.5`
- Managed: OpenAI `text-embedding-3-small`

Compare candidates using the same evaluation dataset. Record model identity, version and vector dimensionality with each index. Changing embedding models requires re-embedding; vectors from incompatible embedding spaces must not be mixed.

### LLMs

Use managed APIs initially:

- OpenAI as the primary provider.
- Anthropic as the secondary provider.
- Gemini and locally hosted open-weight models can be considered later.

Implement a common LLM-provider interface and keep model selection configurable. Generation and evaluation models must be independently configurable.

Capture provider/model identity, parameters, token usage, latency, estimated cost and errors.

## 5. Evaluation Framework

The Evaluation Engine is a deterministic platform service. Agents may interpret evidence and recommend actions, but should not replace metric computation or governance enforcement.

### Retrieval Metrics

| Metric | Purpose |
|---|---|
| Recall@K | Proportion of relevant chunks retrieved |
| Precision@K | Proportion of retrieved chunks that are relevant |
| MRR | Rank of the first relevant result |
| NDCG@K | Ranking quality with graded relevance |
| Hit Rate@K | Whether at least one relevant result was retrieved |
| MAP@K | Average precision across queries |
| Context Recall | Whether retrieved context contains information needed to answer |

Context Recall is an RAG context-coverage measure; distinguish it in reporting from the six retrieval/ranking metrics.

### Answer-Quality Dimensions

- Faithfulness to retrieved context.
- Answer relevancy.
- Answer correctness against a reference.
- Completeness.
- Context precision.
- Hallucination / unsupported-claim assessment.

Use deterministic checks, reference-based evaluation and LLM-as-a-judge. Keep individual scores visible rather than collapsing all dimensions into one score by default.

### Evaluation Datasets

Support both:

- Manually curated question, reference-answer and relevance-labelled examples.
- LLM-generated examples derived from source documents and reviewed/validated by a human.

Retain source-document references and ground-truth relevance labels.

### Evaluation Execution Modes

- **Offline:** Evaluate datasets and candidate configurations before promotion.
- **Online:** Monitor production behaviour and quality signals.
- **Regression:** Compare candidate prompt versions against an established baseline.

Also capture latency, token usage, cost and reliability.

## 6. Agent Architecture

Use LangGraph for stateful workflows and conditional routing. Keep deterministic services responsible for business rules, evaluation calculations, permissions and governance.

### Four Agents in the January MVP

| Agent | Responsibility |
|---|---|
| Evaluation Agent | Interpret evaluation results and explain quality changes or gaps |
| Regression Analysis Agent | Investigate regressions and correlate them with prompt versions, configurations and traces |
| Diagnostic Agent | Investigate failures and produce evidence-backed hypotheses |
| Prompt Optimization Agent | Propose candidate prompt improvements and submit them for evaluation |

Agents should be invoked when relevant rather than forced into one fixed sequence. Agent outputs should include supporting evidence and uncertainty where appropriate. Agents cannot approve or promote their own changes.

Other agents in the broader architecture remain future candidates, not January MVP commitments.

## 7. Asynchronous Task Processing

Use Celery with Redis for long-running work such as:

- Dataset ingestion and processing.
- Batch evaluation.
- Prompt-version comparisons.
- Regression analysis.
- Prompt-optimization experiments.
- Embedding generation and document indexing.

FastAPI exposes APIs and task status. PostgreSQL remains the source of truth for business records and results; Redis is not the system of record.

## 8. Observability

Use OpenTelemetry-compatible instrumentation and Langfuse for LLM trace and experiment visibility. PromptOps retains ownership of its application-specific trace schema, analytics and product logic.

A RAG execution trace should connect:

1. User request.
2. Prompt version and configuration.
3. Retrieval operation and retrieved chunk references.
4. Context construction.
5. LLM invocation.
6. Generated response.
7. Evaluation results, where applicable.

Capture latency, token usage, estimated cost, errors and relevant configuration metadata.

Avoid exposing sensitive document contents or secrets in traces; apply access controls and data-retention policies.

## 9. Governance and Lifecycle

Use Amazon Cognito for authentication and application-level RBAC for authorization. Exact roles and permission mappings are deferred for a later governance design decision.

Proposed prompt lifecycle:

`Draft → Evaluation → Pending Approval → Approved → Deployed`

Failed candidates return for improvement. Promotion and rollback require deterministic policy enforcement and authorized human approval. Agents can recommend but cannot authorize or execute a privileged promotion independently.

Maintain traceable approval, promotion and rollback records.

## 10. Deployment Direction

Initial deployment direction:

- Docker containers.
- AWS ECS Fargate for application services.
- Amazon RDS for PostgreSQL.
- Amazon ElastiCache for Redis.
- Amazon Cognito for authentication.
- Amazon S3 for document and artifact storage.

Kubernetes is not required for the initial MVP.

Infrastructure sizing, network topology, secrets management, backup/restore, retention, security hardening and cost estimates need implementation-stage design.

## 11. Validation Before Production

1. Confirm Docling parsing quality on the reference document set.
2. Validate LlamaIndex integration and identify which runtime components PromptOps owns directly.
3. Benchmark Qdrant retrieval and filtering for the expected MVP workload.
4. Benchmark BGE-base-en-v1.5 against OpenAI text-embedding-3-small on the same dataset.
5. Select exact OpenAI and Anthropic model IDs based on availability, cost and evaluation.
6. Define chunk-size and overlap defaults using representative documents.
7. Define metric implementations, ground-truth labelling rules and acceptance thresholds.
8. Define trace privacy, retention and redaction requirements for Langfuse/OpenTelemetry.
9. Define Celery task idempotency, retries, timeouts and failure handling.
10. Define the detailed Cognito/RBAC model and governance approval policy.
11. Validate AWS service costs and deployment topology.

## 12. Architectural Principles

- Keep PromptOps independently deployable and useful without CoreFlow AI.
- Keep platform business logic separate from third-party frameworks.
- Keep provider choices configurable and replaceable where practical.
- Separate deterministic services from agent reasoning.
- Make evaluation evidence-based and reproducible.
- Keep governance and privileged actions deterministic.
- Preserve traceability across prompts, configurations, evaluations and deployments.
- Introduce complexity incrementally; do not implement future capabilities prematurely.

---

**Implementation note:** This document records the current MVP working baseline. It does not replace the broader PromptOps AI system architecture. Update the project decision log when individual choices are validated or formally locked.

## 3.1 High-Level Component Architecture

The following diagram illustrates the major components of the PromptOps AI MVP and their relationships.

```mermaid
flowchart TB
    U[User / Developer]

    subgraph API["Application Layer"]
        FA[FastAPI]
        AUTH[Authentication - Cognito]
        RBAC[Authorization - RBAC]
    end

    subgraph CORE["PromptOps Core Services"]
        PR[Prompt Registry]
        RR[RAG Runtime]
        EE[Evaluation Engine]
        GOV[Governance Engine]
        OBS[Observability Service]
    end

    subgraph AGENTS["Agent Layer - LangGraph"]
        EA[Evaluation Agent]
        RA[Regression Analysis Agent]
        DA[Diagnostic Agent]
        PA[Prompt Optimization Agent]
    end

    subgraph INFRA["Infrastructure and Data Layer"]
        PG[(PostgreSQL)]
        QD[(Qdrant)]
        S3[(Amazon S3)]
        RD[(Redis)]
        LF[Langfuse]
    end

    subgraph PROVIDERS["External Model Providers"]
        EMB[Embedding Providers]
        LLM[LLM Providers - OpenAI / Anthropic]
    end

    U --> FA
    FA --> AUTH
    FA --> RBAC
    FA --> PR
    FA --> RR
    FA --> EE

    PR --> PG
    RR --> PR
    RR --> EMB
    RR --> QD
    RR --> LLM
    RR --> S3

    EE --> PG
    EE --> EA
    EE --> RA
    RA --> DA
    DA --> PA

    EA --> GOV
    PA --> EE
    GOV --> PG

    RR --> OBS
    EE --> OBS
    AGENTS --> OBS
    OBS --> LF

    FA --> RD
    RD --> AGENTS
    RD --> RR
```

The diagram represents logical component relationships. It does not imply that every component must be deployed as an independent microservice.

## 3.2 Asynchronous Execution

Celery workers execute long-running operations such as document ingestion, batch evaluation, regression analysis and prompt optimization. Redis acts as the message broker, while PostgreSQL persists business results and execution metadata.

Agent workflows are coordinated through LangGraph and can be triggered by relevant platform workflows.


## 3.3 End-to-End RAG Execution Flow

The following sequence illustrates how a user request is processed by the reference RAG application.

```mermaid
sequenceDiagram
    actor User
    participant API as FastAPI
    participant PR as Prompt Registry
    participant RAG as RAG Runtime
    participant QD as Qdrant
    participant EMB as Embedding Provider
    participant LLM as LLM Provider
    participant OBS as Observability

    User->>API: Submit question
    API->>PR: Resolve active prompt version
    PR-->>API: Prompt and configuration
    API->>RAG: Execute RAG request

    RAG->>EMB: Generate query embedding
    EMB-->>RAG: Query vector

    RAG->>QD: Similarity search + metadata filters
    QD-->>RAG: Relevant document chunks

    RAG->>RAG: Construct context
    RAG->>LLM: Submit prompt + context + question
    LLM-->>RAG: Generated answer

    RAG->>OBS: Emit execution trace and metrics
    RAG-->>API: Return answer and references
    API-->>User: Display response

    Note over OBS: Capture latency, tokens, cost and errors
```

### Execution considerations

- Prompt version resolution must be traceable.
- Retrieval results should retain document and chunk references.
- Context construction should respect model context limits.
- LLM invocation should handle timeouts and provider failures.
- The final response should include source references where supported.
- Execution traces should capture operational metadata without unnecessarily exposing sensitive document contents.
- Evaluation can subsequently consume the execution record for quality assessment.
## How does an LLM identify whether a user message is intentional or accidental. Like User type only V, T, or sdfhfj?

There isn't one fixed mechanism. We can implement this using a combination of techniques.

**Input validation / heuristic checks**

Before sending the message to the LLM, we can apply some basic checks.

- Message length.
- Whether it contains meaningful words.
- Whether it is a valid response in the current conversation context.
- Whether it matches an expected format.

But remember, a one-character message is not necessarily accidental. It could be a valid answer where user choose Options like A or B.

**LLM-based intent classification**

We can introduce a small classification step before the main LLM response.

For example, define three possible categories:

- VALID_QUERY
- INCOMPLETE_QUERY
- POSSIBLY_ACCIDENTAL

`prompt` - 

```
Classify the user's latest message based on conversation context.

Categories:
1. VALID_QUERY
2. INCOMPLETE_QUERY
3. POSSIBLY_ACCIDENTAL

User message: "V"

Return only the category.
```

The `classifier` might identify V as possibly accidental and ask the user for clarification.

**Context-aware classification**

This is particularly important.

`Consider two scenarios:`

```
Scenario A:

Assistant: "Which option do you prefer, A or B?"
User: "A"

This is a valid response.

Scenario B:

Assistant: "Explain Python decorators."
User: "V or afhwf"

This is likely an incomplete or accidental message.
```
So, the LLM should consider the previous conversation, not just the latest message.

---------------

## Scenario - Fraud Detection Check

"Suppose we need to build an AI-powered agent system for an insurance or banking application. The system should `detect potentially fraudulent transactions` and also perform various banking operations, such as checking account balances, processing payments, verifying transactions, and retrieving customer information.

**How would you design this agent-based system? What agents would you create, how would they communicate with each other, and how would you ensure security, accuracy, and reliability?"**


### High Level Architecture 

I would use a `Supervisor Agent` with ``multiple specialized agents``, orchestrated using LangGraph.


```
                  User Request
                       |
                       v
              React Frontend
                       |
                       v
                Supervisor Agent
                       |
              Understand User Intent
                       |
              Route to Appropriate Agent
                       |
          +------------+------------+-------------+
          |            |            |             |
          v            v            v             v
    Fraud Detection  Transaction   Account     Insurance
       Agent           Agent       Agent        Agent
          |            |            |             |
          v            v            v             v
    Fraud Risk      Payments &   Balance &    Policy & Claim
    Assessment      Transfers    Account       Information
                                 Details
          |            |            |             |
          +------------+------------+-------------+
                       |
                       v
              Banking / Insurance
                Backend APIs
                       |
                       v
                Return Response
                       |
                       v
                 User Response
```

### Fraud Detection Branching workflow

```
              1. User Request
             "Transfer ₹50,000"
                     |
                     v
              2. Supervisor Agent
                     |
             Identifies Transaction Intent
                     |
                     v
             3. Fraud Detection Agent
                     |
             Checks Risk Signals and
               Transaction History
                     |
                     v
               Evaluate Risk
                     |
             +-------+-------+
             |               |
             v               v
          HIGH RISK       LOW RISK
             |               |
             v               v
       Block / Flag       Continue to
       Transaction        Authorization
       Escalate for           |
       Review                |
             |               v
             |       4. Transaction Agent
             |               |
             |       Checks Authorization,
             |       Limits, Account Balance
             |       and Customer Confirmation
             |               |
             |               v
             |       5. Banking API
             |               |
             |       Executes Authorized
             |       Transaction
             |               |
             |               v
             |       Returns Transaction Status
             |               |
             +-------+-------+
                     |
                     v
              Final User Response
```

**Fraud detection is primarily the responsibility of the backend fraud detection system, not the LLM agent.**

The important thing is to explain what role the AI agent plays on top of the existing fraud detection system.

**Backend fraud detection engine**

The backend system checks different parameters, for example:

- Transaction amount, Transaction frequency (Multiple transfers within a short period)
- Location, Device (New or unrecognized device)
- Historical behavior - Transaction pattern differs from customer's normal behavior
- Beneficiary - Newly added or suspicious beneficiary

**The backend can use two approaches:**

- `Rule-based engine`: Predefined business rules, such as flagging transactions exceeding a particular threshold.
- `ML-based model`: A trained model that analyzes transaction features and generates a fraud probability or risk score.


### How would you ensure security and reliability?

This is particularly important in banking applications.

I would implement:

1. `Authentication`: Authenticate the customer using the application's identity system.
2. `Authorization`: Verify whether the customer is permitted to perform the requested operation.
3. `Human approval`: Require explicit customer confirmation or additional approval for sensitive transactions.
4. `Guardrails`: Validate agent inputs and outputs; restrict agents to authorized tools.
5. `Audit logging`: Record agent decisions, tool calls, transaction IDs, and outcomes.
6. `Idempotency`: Prevent duplicate payments if an API request is retried.
7. `Error handling`: Handle API failures, timeouts, and retries safely.

------------------

## Scenario : Multi-Agent RAG System for Financial Year Comparison

Suppose we have a React-based application with a RAG architecture. We have loaded financial documents covering the last 8–10 years, organized by financial year. Additionally, some structured business data is available in our database.

Now, a user wants to compare business performance across the last three financial years, including sales, profit, loss, number of orders, and customer queries.

For example, the user asks: 'Compare sales, profit, loss, orders, and customer queries for the last three financial years and provide a summary.'

**How would you design an agent-based system that retrieves information from both the document knowledge base and the database, performs comparisons, generates insights, and finally displays the results in a structured table format in the React application?**

I would build a `Hybrid RAG + Multi-Agent System` using `LangGraph` because we have two different data sources:

- `Unstructured data`: Financial reports, PDFs, annual reports, and business documents.
- `Structured data`: Sales, profit, loss, orders, and customer queries stored in a relational database.

The system should retrieve information from both sources and combine it before generating the final comparison.

**Document ingestion pipeline**

First, I would implement a document ingestion pipeline to `load financial documents` covering the last 8–10 years. I would use `appropriate document loaders` for PDF extraction and `OCR` libraries such as RapidOCR for scanned documents. After extraction, I would apply a suitable `chunking strategy`, `attach metadata` such as financial year and document type, generate `embeddings`, and store them in a `vector database`.

**Query processing and multi-agent workflow**

Now suppose the user asks:

"Compare sales, profit, loss, number of orders, and customer queries for the last three financial years."

**Step 1: Supervisor Agent – Query understanding**

- It will check Requested metrics like Sales, Profit, Loss and Orders.
- Time Period. like three years.
- Data source - Database and document knowledge base.

**Step 2: Database Retrieval Agent**

This agent `invokes backend API tool`s to fetch structured financial data from the database. The API can use SQL queries with financial-year filters to retrieve the required metrics.

**Step 3: RAG Retrieval Agent**

This agent retrieves relevant information from the vector database. The RAG agent retrieves relevant sections from annual reports, financial summaries, and other documents.

**Step 4: Data Validation and Comparison Agent**

Once both agents return their results, we combine the data. This Comparsion agent will check

- Whether all three financial years are available.
- Whether the required metrics are present.

Then it invokes a deterministic `Python comparison function` to calculate differences and percentage changes.

**Step 5: Summary Generation Agent**

Now we pass the validated comparison results and relevant document context to the LLM. It will generate a business summary and insights.

For the final response, I `would use Pydantic structured output` to enforce a predefined JSON schema containing yearly metrics and a summary. The Python backend would return this JSON to the React application, where we can render the financial comparison in a table format along with the summary.

```py
from pydantic import BaseModel
from typing import List

class YearMetrics(BaseModel):
    financial_year: str
    sales: float
    profit: float
    loss: float
    orders: int
    customer_queries: int

class ComparisonResponse(BaseModel):
    yearly_data: List[YearMetrics]
    summary: str
```

**LangGraph state management and monitoring**

```py
class ComparisonState(TypedDict):
    user_query: str
    financial_years: list
    requested_metrics: list
    database_results: dict
    retrieved_documents: list
    comparison_results: dict
    final_response: dict
```

Throughout the workflow, LangGraph would manage `nodes, edges, conditional routing`, and shared state. I would also integrate `LangSmith` for tracing and monitoring, and use a `checkpointer` when conversation persistence or workflow recovery is required.

---------------------------

## Why we use vector database to use the embeddings? Can we use MongoDB or any SQL database?

**Tradition database**

You can absolutely store embeddings in MongoDB or a relational database. 

It is not mandatory to use a dedicated vector database. `However, the database must support efficient vector similarity search`, or you need to implement that search yourself.

A normal relational database is designed primarily for structured data like exact SQL Queries, Filtering. But in a traditional relational database, searching for semantically similar document chunks is `not a built-in capability`.

The `challenge` is that you may need to implement similarity calculations, indexing, and optimization yourself if your database does not support vector search.

**Vector database**

A vector database is designed to store and retrieve high-dimensional vectors efficiently.

Vector database uses a similarity metric, such as `cosine similarity`, to find relevant vectors.

These database support **approximate nearest-neighbor (ANN)** indexes such as `HNSW` or `IVF`.

-----------

## What is the difference between keyword search, semantic search, and hybrid search?

**Keyword search** finds documents based on matching words or terms.

Document: "Company revenue increased by 20% in FY 2024-25."

User query: "Show me revenue growth."

The search engine looks for matching keywords such as "revenue" and "growth".

**Semantic Search**

Semantic search focuses on the meaning and context of the query rather than just matching exact words.

**Hybrid Search**

Hybrid search combines keyword search and semantic search. The results are combined using a `ranking method such as Reciprocal Rank Fusion (RRF)`.

----------

## If we uploaded 1000 documents. So When user ask a query, Does system match user query embedding with each and all vectors?

There are two common approaches.

**Approach A: Exact Search (Brute Force)**

The database calculates the distance between the query vector and every stored vector.

**Approach B: Approximate Nearest Neighbor (ANN)**

For large datasets, vector databases commonly `use indexing techniques such as HNSW or IVF`.

Instead of exhaustively comparing the query against every vector, the index helps navigate toward promising nearby vectors.

For example, `HNSW (Hierarchical Navigable Small World)` uses a hierarchical graph structure to efficiently explore neighboring vectors.

**we don't manually configure HNSW or other indexing algorithms in everyday LangChain projects.** They are often handled automatically by the vector database.

---------------------

## Question - Agent selection

**Suppose our AI system has thousands of tools available. When a user submits a query, how will an AI agent identify and select the most appropriate tool?**

`If we bind all tools at once with LLM - `

```
tools = [1000 tools]
llm =  model.bind_tools(tools)
```

That would increase prompt size, token consumption, latency, and the chances of selecting an incorrect tool. We should not expose thousands of tool definitions directly to the LLM for every request. 

Instead, we can **use a multi-stage tool-selection mechanism**.

### Step 1: Tool Registry

Maintain a `centralized registry` containing `metadata` for every available tool. Every tool should have Tool name and description, Input parameter schema, Required permissions, Domain, API endpoints or implementation reference.

We convert this tool registery all details to Embedding and Store this in Vector database.

### Step 2: Intent Classification

When a user submits a query, an LLM or `intent-classification layer` identifies what the user wants.

This layer use LLM and return intent of User query based on a System Prompt. And It returns intent like Money transfer, Profile details, General query OR Invalid intent, Accidental Input etc..

### Step 3: Tool Discovery / Retrieval

Instead of passing all thousands of tools to the LLM, we `search the tool registry using the identified intent and query`.

**We can use:**

- `Metadata filtering`: Filter tools by category, domain, or permissions. (Permissions means - Tools are allowed based On User type)
- `Semantic search`: Generate embeddings for tool descriptions and retrieve semantically relevant tools.
- `Keyword search`: Match exact terms or tool names.

For example, the system might retrieve the top 5 relevant tools from thousands of registered tools.

### Step 4: LLM Tool Selection

Now provide the shortlisted tools and their schemas to the LLM.

The LLM selects the appropriate tool based on the user's request and generates the required structured arguments.

-----------------------

## Question - RAG document ingestion and synchronization

Suppose we have a RAG-based application where documents are uploaded and stored in a vector database. These documents contain frequently changing information, such as market research data, and are updated every week.

**How would you design this system and ensure that the RAG application always retrieves the latest information without reprocessing the entire document collection?**

Let's assume we have market research documents that are updated every week.

I would implement the following approach.

### Step 1: Scheduled ingestion

Create a `scheduled background job` that runs weekly using a scheduler such as:

- `Azure Functions with Timer Trigger`
- Apache Airflow
- Celery Beat
- A scheduled GitHub Actions workflow (for simpler use cases)

The job checks the source location, such as `Azure Blob Storage`, SharePoint, or an external market-data source, for newly uploaded or modified documents.

### Step 2: Change detection

We should not process every document again. Maintain document metadata in a database:

Metadata -  document Id, file_name, version, last_modified, content_hash, status.

Generate a `SHA-256 hash` for each document. (We have details in file Interview_Preparations\6_ai_system_design.md)

- New document → Process it.
- Existing document with changed hash → Reprocess it.
- Existing document with unchanged hash → Skip it.
- Deleted document → Remove its associated chunks from the vector database.

### Step 3: Incremental processing

Process new or updated document and save in vector storage.

### Step 4: Metadata and version management

Update metadata.

### What about reliability?

For a production-level application, I would also consider:

- `Retry mechanism`: Retry failed document processing jobs.
- `Idempotency`: Running the same ingestion job multiple times should not create duplicate chunks.
- `Monitoring`: Track successfully processed, failed, and pending documents.

-----------------

## Chunk Size - Larger size vs Small Size

For example, suppose we have a PDF containing 10,000 words.

- Small chunks: 200 words per chunk.
- Large chunks: 1,000 words per chunk.

### Small chunk sizes

Advantages

1. **Better retrieval precision:** Smaller chunks contain focused information, so the retrieved content is more specific to the user's query.
2. **Less irrelevant information:** The LLM receives less unnecessary context.
3. **Efficient token usage:** Smaller retrieved chunks generally consume fewer LLM context tokens.

Disadvantages

1. **Loss of context:** A small chunk might contain only part of a sentence or explanation.
2. **Broken information:** Related information might be split across multiple chunks.
3. **More embeddings:** Smaller chunks create more records in the vector database, increasing storage and indexing overhead.

Example:

Suppose a document contains:

```
Chunk 1:
The insurance premium depends on the customer's age.

Chunk 2:
It also depends on the selected coverage and medical history.
```

If the user asks, "What factors determine insurance premiums?", retrieving only Chunk 1 might give an incomplete answer.

### Large chunk sizes

Advantages

1. **Better context preservation:** Related information stays together.
2. **More complete answers:** The LLM receives a broader explanation.
3. **Fewer embeddings:** Compared with small chunks, fewer vectors are generally generated for the same document.

Disadvantages

1. **Lower retrieval precision:** A chunk may contain relevant information mixed with unrelated content.
2. **Higher token consumption:** More text is passed to the LLM.
3. **Potentially diluted semantic representation:** A single embedding represents a larger amount of potentially unrelated information.

### What is the ideal chunk size?

There is `no universally ideal chunk size`. It depends on the document type, query patterns, embedding model, and retrieval strategy.

For example:

| Document type              | Possible starting chunk size |
| -------------------------- | ---------------------------- |
| FAQ documents              | 200–400 tokens               |
| General business documents | 500–800 tokens               |
| Detailed financial reports | 800–1,200 tokens             |
| Technical documentation    | 500–1,000 tokens             |

### What is Chunk Overlap?

This is a related concept that interviewers frequently ask.

Chunk overlap means `repeating a small portion of the previous chunk in the next chunk` to preserve context across boundaries.

**Advantages:**

- Preserves context between chunks.
- Reduces the chance of losing important information at boundaries.
- Helps retrieve related information that spans two chunks.

**Disadvantages:**

- Creates duplicate content.
- Increases storage and embedding costs.
- Can return redundant results during retrieval.

-------------------

## Which Loader you use when document contains layouts, tables?

`PyMuPDFLoader` is a good choice, it is better than `Unstructured Loader`, depending on the document structure and extraction requirements. 

**PyMuPDFLoader works well for** -  Text extraction, Headings and paragraphs, Lists, Table extraction, Image extraction, Layout understanding.

```py
loader = PyMuPDFLoader(
    "document.pdf",
    mode="page",
    extract_tables="markdown",
    extract_images=True,
    images_parser=LLMImageBlobParser( # understand images inside a PDF using a Vision LLM, such as GPT-4o.
        model=ChatOpenAI(model="gpt-4o")
    )
)

```

**Challenge** - Cost increase because of additional LLm call for images.

For a large document collection, I would `consider an OCR-based approach first`, and use a vision LLM only when necessary.

You `can use an OCR library like (EasyOCR, PaddleOCR) alongside PyMuPDFLoader`.

**Can use PyPDFLoader** - it supports an `images_parser` configuration that takes `RapidOCRBlobParser` for image extraction and processing. But PyPDFLoader is not a dedicated layout-aware table extraction tool.

-----------

## Question - Propose AI Feature for E commerce application

Suppose we have an **existing e-commerce application** that currently doesn't have any AI-powered features. As an AI Engineer, what AI-driven features or solutions **would you propose to the client to improve customer experience**, and make the platform more intelligent?

I would **first analyze** app and business objectives, customer journey, and available data. Based on that, I would propose AI features across five major areas.

**Recommend products** based on browsing history, purchase history, preferences and similar customer behavior.

**AI-powered shopping assistant** Integrate a conversational chatbot using an LLM. Allow customers to search products using natural language. Ask for any product specification, policy and delivery.

**Semantic product search** Understand the meaning and intent behind customer queries And retrieve relevant products even when the exact keywords don't match.

**Customer support automation** - Build an AI-powered customer support assistant.

**Fraud detection**: Identify suspicious orders and payment patterns using ML models.

------------

## Question - Propose AI Feature for Banking application

**AI Banking Assistant**: Conversational chatbot to answer customer queries about accounts, loans, cards, transactions and banking services.

**RAG-Based Knowledge Assistant**: Retrieve accurate information from banking policies, FAQs, product documents and compliance guidelines.

**Fraud Detection**: Use ML models to identify suspicious transaction patterns and potentially fraudulent activities in real time.

**Customer Sentiment Analysis**: Analyze customer feedback, complaints and support conversations to identify dissatisfaction and recurring issues.

**Credit Risk Assessment**: Use ML models to evaluate customer creditworthiness based on financial and historical data.

**Personalized Financial Recommendations**: Analyze customer spending and financial behavior to suggest suitable savings plans, loans and banking products.

-----------

## All required Components to design RAG application with 10000 documents.

Here is the complete **end-to-end RAG architecture sequence**, from document ingestion to the final response, including the purpose of each component.

## **1. Document ingestion pipeline (offline process)**

| Sequence | Component / Technology | Purpose                                                                                |
| -------- | ---------------------- | -------------------------------------------------------------------------------------- |
| 1        | Document Source        | Collect 10,000 PDF insurance policy documents.                                         |
| 2        | Batch Processing       | Process documents in manageable batches, e.g. 50 PDFs per batch.                       |
| 3        | Incremental Ingestion  | Identify new, modified and deleted documents.                                          |
| 4        | SHA-256 Hashing        | Detect duplicate or modified documents by comparing content hashes.                    |
| 5        | Document Loader        | Extract text, tables, lists and images from PDFs using PyMuPDFLoader or Unstructured.  |
| 6        | OCR / Vision LLM       | Extract text from images using OCR; use Vision LLM for complex charts and diagrams.    |
| 7        | Metadata Extraction    | Capture document ID, page number, policy type, version and other relevant information. |
| 8        | Text Cleaning          | Remove unwanted characters, headers, footers and unnecessary content.                  |
| 9        | Text Chunking          | Divide documents into smaller meaningful chunks using RecursiveCharacterTextSplitter.  |
| 10       | Chunk Overlap          | Maintain contextual continuity between consecutive chunks.                             |
| 11       | Embedding Model        | Convert text chunks into numerical vector representations using OpenAI embeddings.     |
| 12       | Vector Database        | Store embeddings, chunks and metadata in ChromaDB.                                     |

## **2. Query processing and retrieval pipeline (online process)**

| Sequence | Component / Technology       | Purpose                                                                         |
| -------- | ---------------------------- | ------------------------------------------------------------------------------- |
| 13       | React Frontend               | Accept customer queries through the application.                                |
| 14       | API Gateway / Authentication | Authenticate users and validate access permissions.                             |
| 15       | Input Guardrails             | Detect malicious, irrelevant or invalid user inputs.                            |
| 16       | Intent Classifier            | Identify the query intent, such as policy information, claims or eligibility.   |
| 17       | Query Embedding              | Convert the user's query into a vector using the same embedding model.          |
| 18       | Retriever                    | Search the vector database for relevant document chunks.                        |
| 19       | Metadata Filtering           | Restrict retrieval based on policy type, document version and user permissions. |
| 20       | MMR Search                   | Retrieve relevant but diverse chunks and reduce redundant results.              |
| 21       | Reranking                    | Reorder retrieved chunks based on their relevance to the user query.            |
| 22       | Context Preparation          | Combine the most relevant chunks and their metadata into the final context.     |

## **3. Answer generation and response pipeline**

| Sequence | Component / Technology | Purpose                                                                     |
| -------- | ---------------------- | --------------------------------------------------------------------------- |
| 23       | Prompt Template        | Combine system instructions, user query and retrieved context.              |
| 24       | LLM                    | Generate an answer using GPT-4o based on the provided context.              |
| 25       | Output Guardrails      | Validate the generated answer for relevance, safety and unsupported claims. |
| 26       | Source Citations       | Include policy document names, sections and page references.                |
| 27       | Response API           | Return the generated answer and citations to the frontend.                  |
| 28       | React Frontend         | Display the final response to the customer.                                 |

## **4. Evaluation and monitoring (continuous process)**

| Component               | Purpose                                                                        |
| ----------------------- | ------------------------------------------------------------------------------ |
| RAGAS                   | Evaluate context precision, context recall, answer relevancy and faithfulness. |
| Logging and Tracing     | Track retrieval results, LLM calls, errors and execution flow.                 |
| Performance Monitoring  | Monitor latency, token consumption, cost and failures.                         |
| User Feedback           | Collect feedback to improve retrieval and answer quality.                      |
| Re-ingestion Monitoring | Track document updates, ingestion failures and vector database freshness.      |

--------------

## Question -  Incorporate Human Feedback

Suppose we have **implemented a feedback mechanism** in our RAG-based application where users can like or dislike AI-generated responses. If a user dislikes a response, **how would you capture that feedback, identify the reason behind the poor response**, and improve the system so that similar incorrect or irrelevant responses are less likely to occur in the future?"

### feedback-driven continuous improvement mechanism

I would implement a feedback-driven continuous improvement mechanism. I would not directly change the LLM or its knowledge base whenever a user dislikes an answer. First, I would identify the root cause.

**1. Capture user feedback**

Capture Query, Response, Context, Document Id, version, Prompt, User feedback.

**2. Store feedback for analysis**

Store feedback in a `separate feedback database`.

**3. Analyze the feedback** - Important step

In a real-world RAG application, we `should not manually review every piece of feedback`.

I would create a `scheduled evaluation pipeline` that processes the collected feedback.

### LLM-as-a-Judge approach

We can use an **LLM-as-a-Judge approach**. We already have Question, response, context and user feedback. We can pass these to another LLM with an evaluation prompt. This does not required ground truth.

**Evaluation prompt:**

```
"Evaluate the generated answer against the user's question and retrieved context. Identify whether the answer is factually supported, relevant, complete and grounded in the context. Also identify possible reasons why the user might have disliked the response."

The evaluator can classify the response into categories - Faithfullness, Answer Relevency, Context relevency, Completeness and MisInformation.
```

This generate an automate Report. 
```
Issue identified	    Negative feedback cases
Irrelevant retrieval	12
Incomplete answers	    8
Unsupported answers	    6
Outdated information	3
Response formatting	    1
Total	                30
```

### Human Evaluation

For critical banking or insurance questions, domain experts `review a sample of responses and validate` whether they are actually correct.

### Build a Golden Evaluation Dataset

Select representative user questions and ask domain experts to provide expected answers or reference documents. Maintain this dataset and run regression evaluations whenever you modify the RAG pipeline.

**Prevent similar issues in the future**

I would `maintain a feedback history` and `evaluation dataset` containing negative examples.

Whenever a new change is introduced, I would `run regression tests against these examples` to check whether previously incorrect responses have improved without breaking correct responses.

-----------------
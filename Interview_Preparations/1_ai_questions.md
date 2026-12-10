
> *"In an agentic workflow, when would you choose LangGraph over a standard sequential LangChain pipeline, and how do you structure state across nodes?"*

"I use a sequential **LangChain** pipeline for fixed, step-by-step flows—like retrieve, then generate. I use **LangGraph** when the workflow needs **loops**, **conditional routing**, or **retries**, such as an agent calling a tool, checking the output, and looping back if something fails.

For **state**, I keep a central shared schema—like a **TypedDict** or **Pydantic** model—with messages, tool results, error status, and a step count. Each **node** does one job and returns only its updated fields so state merges cleanly across the graph."

---

> *Suppose an agent keeps calling the same tool repeatedly or gets stuck in a loop between two steps. How do you prevent, detect, and debug stuck agent loops?*

Use iteration limits (Set a maximum number of steps or tool calls),  
loop detection (Track previous tool calls and agent states),   
Set execution time limits for individual tools,   
state validation,   
stop conditions (Define clear termination conditions), and   
logging (Log tool calls, inputs, outputs, errors, and state transitions) to make agents reliable and prevent infinite execution.

---

> *"What is the Model Context Protocol (MCP), and how does it help when connecting agents to enterprise tools and data?"*

**MCP means - Connect Model with external context with a stadard protocol.**

`MCP (Model Context Protocol)` is an open standard that allows AI applications and agents to connect with external tools, databases, APIs, and enterprise systems in a standardized way.

**How MCP helps:**

1. **Standardization:** Common protocol for connecting AI agents to tools.
2. **Integration:** Connects agents with APIs, databases, and enterprise systems.
3. **Context Sharing:** Provides relevant data to LLMs.
4. **Reusability:** One MCP server can serve multiple AI applications.
5. **Security:** Enables controlled and permission-based access.

Key MCP Components:
- MCP Host: AI application (e.g., Claude Desktop).
- MCP Client: Establishes communication with MCP servers.
- MCP Server: Exposes tools, resources, and prompts to AI applications.

---

> *"In a RAG system, how do you approach chunking and retrieval, and how do you tell whether a hallucination comes from bad retrieval or bad generation?"*

### 1. Chunking and Retrieval

- **Chunking:** Split documents into smaller, meaningful chunks with appropriate chunk size and overlap to preserve context.
- **Embeddings:** Convert chunks into vector embeddings.
- **Retrieval:** Use similarity search or MMR to retrieve the most relevant chunks.
- **Optimization:** Tune chunk size, overlap, Top-K, and use reranking to improve retrieval quality.

### 2. Identifying the source of hallucination

- **Bad Retrieval:** If retrieved chunks don't contain the required information, the issue is with retrieval.
- **Bad Generation:** If retrieved chunks contain the correct information but the LLM generates an incorrect answer, the issue is with generation.

### 3. How to Debug?

Evaluate retrieval using **Precision\@K and Recall\@K**, and generation using **Faithfulness and Answer Relevancy (RAGAS)**.

---

> *"How do you decide between FAISS and Pinecone for a vector store in an AI application?"*

### FAISS vs Pinecone

| FAISS                                  | Pinecone                                         |
| -------------------------------------- | ------------------------------------------------ |
| Open-source vector search library      | Managed vector database                          |
| Runs locally                           | Cloud-based                                      |
| Infrastructure managed by us           | Infrastructure managed by Pinecone               |
| Good for POCs and smaller applications | Good for production and large-scale applications |
| No built-in managed scaling            | Supports managed scaling                         |
| Cost-effective                         | Paid service                                     |

**How I decide:**

- **FAISS:** Choose for local development, POCs, and when we want control over infrastructure.
- **Pinecone:** Choose for production applications requiring scalability, managed infrastructure, and high availability.

--

**Question 6:**

> *"In Python AI pipelines, when do you use `asyncio` versus `multiprocessing`?"*

1\. **asyncio:** Use for I/O-bound tasks, such as API calls, database queries, and LLM requests. It allows multiple operations to run concurrently without blocking.

2\. **Multiprocessing:** Use for CPU-bound tasks, such as document processing, heavy calculations, and image processing. It uses multiple processes and CPU cores for parallel execution.

**Example in AI pipelines:**

- Calling multiple LLM APIs simultaneously → `asyncio`.
- Processing thousands of documents or performing heavy computations → `multiprocessing`.

---

**Question 7:**

> *"In a production agentic system using LLM APIs like OpenAI, how do you control token costs and latency while keeping reliability high?"*

`Latency`: The time taken by a system to respond to a request.  
`Reliability`: The ability of a system to work consistently and correctly without frequent failures.

### How to optimize Cost, Latency & Reliability in a Production AI Agentic System

| Area                 | Optimization techniques                                                                                               |
| -------------------- | --------------------------------------------------------------------------------------------------------------------- |
| **Cost**             | Use smaller models for simple tasks, optimize prompts, set token limits, use caching, manage conversational memory and context window. |
| **Latency**          | Use `asyncio` for parallel API calls, caching, smaller context, optimize Top-K, and use efficient embedding models.   |
| **Reliability**      | Implement retries, timeouts, exponential backoff, fallback models, error handling, and monitoring.                    |
| **RAG Quality**      | Optimize chunk size, chunk overlap, embedding model, Top-K, MMR, and reranking.                                       |
| **Response Quality** | Tune temperature, improve system prompts, maintain relevant conversational memory, and apply output validation.       |

---

**Question 8:**

> *"When would you choose fine-tuning over prompt engineering or RAG?"*

"I start with **prompt engineering** and **RAG** first because they are faster, cheaper, and easier to update when facts change. **RAG** is best when the model needs fresh or private **domain knowledge** with source citations.

I move to **fine-tuning** when we need consistent **output format**, specific **tone or domain style**, better **tool-calling accuracy**, or **lower latency** by teaching behavior into the model instead of sending huge prompts every time—provided we have clean, curated training data."

---

**Question 9:**

> *"How do you secure an agentic AI system against prompt injection, data leakage, and unsafe actions in production?"*

### How to secure an Agentic AI system in production?

| Security area        | Techniques                                                                                     |
| -------------------- | ---------------------------------------------------------------------------------------------- |
| **Prompt Injection** | Input validation, prompt separation, guardrails, and treating external content as untrusted.   |
| **Data Leakage**     | PII masking, data encryption, access control, and avoiding sensitive data in prompts and logs. |
| **Unsafe Actions**   | Human-in-the-loop (HITL), approval before critical actions, and tool permission restrictions.  |
| **Authentication**   | Use OAuth, API keys, JWT, and role-based access control (RBAC).                                |
| **Monitoring**       | Audit logs, activity tracking, output validation, and security monitoring.                     |

------

> *What is Exponential Backoff?*

`Exponential Backoff` is a retry strategy in which we gradually `increase the waiting time after each failed API call`.

```
Attempt	            Waiting time
1st failure	        1 second
2nd failure	        2 seconds
3rd failure	        4 seconds
4th failure	        8 seconds

Formula > delay = base_delay * (2 ** attempt)
```

-----

**Question**

> *"How do you containerize, test, and deploy an agentic AI service reliably using Docker, CI/CD, and evaluation checks?"*

### How to containerize, test, and deploy an Agentic AI service?

"I use Docker to containerize the agentic AI application along with its dependencies.

For testing, I use Pytest for unit, integration, and API testing. I also use RAGAS for evaluating RAG quality.

I configure CI/CD pipelines using GitHub Actions or Jenkins to automate testing, image building, and deployment.

Finally, I deploy using Kubernetes or cloud platforms and monitor latency, token usage, errors, and agent performance."

**Interview takeaway:** Docker → Testing → Evaluation → CI/CD → Deployment → Monitoring.

-------

**Question**

> *What is a multi-model strategy? Have you used this in your AI Project?*

Yes, I have explored a multi-model strategy in my last project. The idea is to avoid using one powerful and expensive model for every request.

A `multi-model strategy` means using different LLMs for different tasks within the same application, depending on their capabilities, cost, latency, and complexity.

For example, in a RAG-based application:

| Task                      | Model            | Reason                           |
| ------------------------- | ---------------- | -------------------------------- |
| Simple query              | GPT-4o-mini      | Lower cost and faster response   |
| Complex reasoning         | GPT-4o           | Better reasoning capability      |
| Local document processing | Llama 3.1 8B     | Local execution and data privacy |
| Embeddings                | Nomic Embed Text | Converts text into vectors       |

To implement this, You can add a `model-selection or routing layer`. Classifies query complexity and requirements. If query have any complex keyword then route to Complex Model (GPT-4o) else route to simple model (GPT-4o-mini).

-------

**Question**

> *"How would you decide whether a query is simple or complex, and how would you implement this model router?"* 

There are Three ways to classify user queries.

**A. Rule-based classification (Python only)** - No LLM cost, Fast execution.

**B. ML-based classification (Python libraries)** - No LLM required but need training examples and a suitable model.

You can use traditional machine learning or NLP libraries to classify queries.

`scikit-learn` - 	Train an intent classification model
`spaCy`	       -  NLP processing and text classification

**C. LLM-based classification** - Can use lightweight LLM to classify the query and return structured output through Pydantic.

----------

**Question**

> *Which Cloud Based and Local Model have You used in your project? And why you choosen those models?*

**Ollama – Local implementation**

`Llama 3.1 8B` - Good balance of response quality and local resource consumption. No cloud API call required for generation.  
`Nomic Embed Text v1.5` - Designed for text embeddings, and works well with semantic search.    

**Cloud Based Models**

**OpenAI**

`GPT-4o` – For complex reasoning and high-quality responses.  
`GPT-4o-mini` – For faster and cost-effective tasks.

**Google Gemini:**

`Gemini 2.5 Pro` – For complex reasoning and long-context document analysis.  
`Gemini 2.5 Flash` – For faster responses and cost-efficient agent workflows.  
`gemini-3.5-flash-lite` - For smaller task. (Also some free request are also available)

## Question

> *Explain your AI project?*

One of the AI applications I worked on was a **Vendor Quotation Intelligence System**, designed to simplify the analysis and comparison of multiple vendor quotations.

**The business problem was** that procurement teams received multiple quotation documents in PDF format and had to manually review them to compare pricing, specifications, delivery timelines, and terms and conditions. This was a time-consuming process.

**We developed** an AI-powered document intelligence application using Python, LangChain, and RAG architecture.

The application allowed users to upload multiple quotation documents. We extracted the text, split it into chunks, generated embeddings, and stored them in a vector database.

We then **implemented a conversational interface** where users could ask questions across the uploaded documents. Using the RAG pipeline, the system retrieved relevant information and passed it as context to the LLM to generate grounded responses.

We also explored agentic capabilities using **custom tools for tasks such as comparing vendor pricing, calculating differences**, and generating structured comparison summaries.

For **evaluation**, we used RAGAS to assess response quality, retrieval relevance, and faithfulness.

## Question

> *Which Vectore Storage have you choosed and why?*

I used Chroma DB for the Vendor Quotation Intelligence System story, particularly because it provides more database-oriented features than FAISS. 

ChromaDB provides additional database capabilities such as `document management, metadata storage, filtering, and persistence`.

we stored quotation chunks along with metadata such as vendor name, quotation ID, and document name. This allowed us to perform semantic similarity searches as well as metadata-based filtering.

Another advantage is persistence, which allows us to retain vector data across application restarts.

----------
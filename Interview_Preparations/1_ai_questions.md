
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

- * → Multiplication
- ** → Power (exponentiation)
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

## Question

> *Explain the architecture you chose for developing your AI applications. What were the key components of the architecture?*

The important thing is to explain the architecture as a complete workflow, from document ingestion to the final LLM response.

For my Vendor Quotation Intelligence System, I chose a `Retrieval-Augmented Generation (RAG) architecture` because the main requirement was to analyze multiple vendor quotation documents and answer questions based on their actual content.

I divided the architecture into the following key components:

**Document Ingestion and Preprocessing** -  We received PDf files and excel file. For Excel data, I used Pandas to load and preprocess the data, and for PDf files, I used document loaders to extract the text.

**Text Splitting and Chunking** - divided large documents into smaller chunks with some overlap. Used `RecursiveTextSplitter`.

**Embedding Generation** -  used an embedding model to convert the text chunks into embeddings.

**Vector Database** - Used ChromaDB.

**Retrieval and RAG Pipeline** - When a user submits a question, the system converts the query into an embedding and searches the vector database for relevant chunks. The retrieved information is then passed to the LLM as context.

**LLM and Response Generation** - I used LangChain to orchestrate the RAG pipeline and Ollama to run the local LLM. Also used Cloud Model for complex queries.

**Evaluation** - I used RAGAS to evaluate the quality of the RAG pipeline.

## Question

> *What challenges or problems did you face while developing your AI applications, and how did you troubleshoot and resolve them?*

During development, I faced a few challenges.

**First, retrieval quality:** Initially, the system sometimes retrieved chunks that were semantically related to the query but did not contain the exact information required. I `experimented with chunk size, overlap, and MMR retrieval parameters` to improve retrieval relevance.

**Second, hallucinations:** Sometimes the LLM generated information that was not available in the source documents. To address this, I `refined the prompt to instruct the model` to use only the retrieved context and explicitly mention when the information was unavailable.

**Third, document extraction:** Some PDF documents contained scanned content, which could not be extracted properly using normal text extraction. I `explored OCR using RapidOCR` to handle these documents.

**Fourth, data quality:** Vendor information in CSV and Excel files could contain duplicate records, missing values, and inconsistent formats. I `used Pandas for preprocessing, validation`, and standardization before converting records into documents for embedding generation.

**Finally, evaluation:** It was important to measure whether the application was actually providing reliable answers. I `integrated RAGAS and evaluated metrics such as faithfulness, answer relevancy, context precision, and context recall`. Based on the results, I iteratively improved the retrieval configuration and prompts.

These iterations helped me understand that building a good RAG application is not just about connecting an LLM to a vector database. Document quality, retrieval accuracy, prompt design, and evaluation are equally important.

-----------

## Question

> *What techniques you choose for the prompt optimization and why that is important?*

1. **Role Prompting** - Define the LLM's role, e.g., Vendor Analysis Assistant.
2. **Clear Instructions** - Provide specific instructions to avoid ambiguous responses.
3. **Context Grounding** - Instruct the LLM to answer only using retrieved context to reduce hallucinations.
4. **Positive Prompting** - Tell the LLM what it should do.
5. **Negative Prompting** - Tell the LLM what it should avoid doing.
6. **Few-shot Prompting** - Provide sample inputs and outputs to demonstrate expected responses.
7. **Structured Output** - Specify the expected response format, such as JSON or a table.
8. **Conversation Summarization** - Pass a summary of previous conversations instead of the entire chat history to reduce token usage.
9. **Iterative Testing** - Test prompts, identify issues, and refine instructions.

### Why is Prompt Optimization Important?

- Reduces hallucinations.
- Improves answer accuracy and relevance.
- Provides consistent responses.
- Reduces unnecessary token consumption.
- Improves overall user experience.

----------

## Question

> *How you implemented cache mechanism in your AI application and why caching is important for the AI applications?*

In my AI application, I used caching to avoid repeated LLM calls for identical queries.

- **Cache Storage** - Store query-response pairs in a cache using the query as the key.
- **Cache Lookup** - Before calling the LLM, check whether the query already exists in the cache.
- **Cache Hit** - If found, return the cached response without calling the LLM.
- **Cache Miss** - If not found, call the LLM, store its response in the cache, and return it.
- **TTL (Time To Live)** - Set an expiry time so outdated responses are automatically removed.

This is a basic in-memory caching example.

### Why is caching important?

1. **Reduced Latency** - Returns cached responses faster.
2. **Cost Optimization** - Reduces repeated LLM API calls.
3. **Performance** - Improves application response time.
4. **Reduced Load** - Reduces unnecessary requests to the LLM.
5. **Scalability** - Helps handle repeated queries efficiently.

--------------------

## Question

> *What are Guardrails in Generative AI, and how do you implement them in your AI applications?*

`Guardrails` - A set of techniques, rules, and validation mechanisms to secure and control AI applications, Input, Processing and Output. There are various defined Validators in Guardrails Ai which we use to validate our application. 

More details read in `Tutorials\GenAI\4-guardrails.md`

---------------

## Question

> *What chunking strategies did you use in your RAG applications? How do you decide the chunk size and chunk overlap?*

> *How do you evaluate whether your chunking strategy, chunk size, and overlap are working effectively in a RAG application?*

I experimented with different chunking strategies, including `fixed-size chunking`, `character-based splitting`, `recursive character text splitting`, and `semantic chunking`.

For my RAG application, I `selected Recursive Character Text Splitting` because it tries to preserve document structure and context by splitting text using separators such as paragraphs and sentences.

I `initially used` a chunk size of 1000 characters and an overlap of 200 characters.

To evaluate whether these values were suitable, I `used RAGAS metrics` such as context precision, context recall, faithfulness, and answer relevancy.

I can `further experiment with different chunk sizes and overlap values` using the same dataset and test queries, compare the evaluation scores, and `select the configuration that provides better retrieval` quality and answer accuracy

----------------------------

## Question 

> *How do you handle agent loop errors in Agentic AI systems?*
> *How would you debug and resolve infinite agent loops in LangGraph?*

In agentic AI systems, an agent can sometimes `get stuck repeatedly calling the same tool` or retrying an action without making progress.

I handle these situations using the following techniques:

1. **Maximum iteration limit:** Set a maximum number of steps to prevent endless agent execution.
2. **Loop detection:** Track repeated tool calls or identical actions and stop when the agent is not making progress.
3. **Error handling:** Use `try-except` blocks to handle tool failures gracefully.
4. **Controlled retries:** Retry failed operations only a limited number of times, using exponential backoff where appropriate.
5. **Timeout:** Set execution time limits for long-running operations.
6. **State validation:** Validate agent state after each execution step.
7. **Logging and monitoring:** Log tool calls, state transitions, errors, and execution time to identify the root cause.

-------------

In LangGraph, `infinite loops usually happen because of` incorrect conditional routing, missing termination conditions, or improper state updates.

I would follow these steps to debug these errors:

1. **Inspect graph edges:** Check whether conditional edges are routing the agent back to the same node unnecessarily.
2. **Check termination conditions:** Ensure the graph returns `END` when the task is completed.
3. **Inspect state updates:** Verify that each node updates the state correctly and that the agent makes progress.
4. **Check repeated tool calls:** Identify whether the agent is calling the same tool repeatedly with identical arguments.
5. **Set recursion limit:** Configure a recursion limit as a safety mechanism.
6. **Add error handling and logging:** Capture node execution, tool responses, and errors to identify where the loop starts.

---------------

## Question

> *What is the difference between a traditional RAG pipeline and an Agentic AI system? When would you choose one over the other?*

The key difference is that traditional `RAG follows a predefined retrieval-and-generation pipeline`, whereas `Agentic AI can dynamically decide` what actions to take, which tools to use, and whether additional information is required.

| Traditional RAG                                       | Agentic AI (LangGraph)                                                 |
| ----------------------------------------------------- | ---------------------------------------------------------------------- |
| Follows a predefined workflow.                        | Can dynamically decide the next step.                                  |
| Retrieves relevant documents and generates an answer. | Can retrieve documents, call tools, analyse results, and repeat steps. |
| Usually uses a single retrieval-and-generation cycle. | Can execute multiple reasoning and tool-calling cycles.                |
| Best for straightforward question answering.          | Best for complex, multi-step tasks.                                    |
| Less orchestration complexity.                        | Requires state management, routing, and loop control.    

**Choose one over other -**

If the `requirement is primarily document-based question answering`, I would prefer traditional RAG because it is simpler, faster, and easier to maintain.

However, if the application requires `multi-step reasoning`, tool calling, calculations, API integrations, or dynamic decision-making, I would prefer an agentic approach using LangGraph.

For example, in a Vendor Quotation Intelligence System, traditional RAG can answer questions about individual quotations. But if the user wants to compare multiple vendors, calculate price differences, evaluate delivery timelines, and generate a recommendation, an agentic workflow would be more suitable.

-------

## Question

> *How do you optimize and control the cost of an AI application?*

1. **Model Selection:** Use smaller, cheaper models for simple tasks and powerful models for complex tasks.
2. **Prompt Optimization:** Keep prompts concise to reduce token consumption.
3. **Context Optimization:** Retrieve only relevant chunks instead of sending unnecessary context.
4. **Caching:** Cache LLM responses and embeddings to avoid repeated processing.
5. **Conversation Management:** Maintain limited chat history or use summarization.
6. **Batch Processing:** Process multiple documents or requests in batches where appropriate.
7. **Rate Limiting:** Restrict excessive or unnecessary API calls.
8. **Monitoring:** Track token usage, API costs, latency, and model consumption.

--------

## Question

> *How will you fine-tune a model for domain-specific knowledge?*

I would follow these steps:

1. **Define the objective:** Identify what domain-specific behaviour or knowledge the model needs to learn.
2. **Prepare the dataset:** Collect domain-specific data, such as healthcare, banking, or vendor quotation data.
3. **Data preprocessing:** Clean the data, remove duplicates, handle missing values, and convert it into the required training format.
4. **Choose a pre-trained model:** Select a suitable base model, such as Llama or Mistral.
5. **Fine-tuning:** Train the model using domain-specific examples. For resource efficiency, I can use LoRA or QLoRA instead of updating all model parameters.
6. **Evaluation:** Test the fine-tuned model using unseen domain-specific questions and evaluate accuracy and response quality.
7. **Deployment:** Deploy the fine-tuned model and monitor its performance.

## Question

> *Why are LLM-based applications more difficult to test compared to traditional applications?*

One of the biggest challenges in testing LLM-based applications is their **non-deterministic behaviour**.

In traditional software, the same input generally produces the same output whether we execute the same operation once or a thousand times.

However, in LLM-based applications, the same input can produce different outputs on each executions. `This makes testing and debugging more challenging`.

For example, if we encounter issues such as:

`Latency issues`: Why is the LLM taking longer to respond?  
`Sudden cost spikes`: Why has token consumption or API cost increased?  
`Hallucinations`: Why is the LLM generating incorrect or fabricated information?
`Incorrect tool selection`: Why did the agent invoke the wrong tool?

It becomes difficult to identify the root cause simply by looking at the final response.

Another challenge is that `LLM-based applications can behave like a black box`. We may see the user's input and the final answer, but without proper instrumentation, we cannot easily understand the intermediate execution steps, model decisions, tool calls, or retrieved context.

That's where **Observability** comes into the picture.

## What is Observability?

Observability is the ability to understand a system's internal state by examining its external outputs, such as logs, metrics, and traces.

It helps us:

Diagnose issues and identify root causes.  
Understand application performance and latency.  
Track token consumption and operational costs.  
Monitor reliability and detect failures.  
Understand the execution flow of LLMs and agents.  

Essentially, observability helps us answer one important question:

"Why is something happening inside the system, even when we didn't anticipate that problem?"

**LangSmith** is a unified observability & evaluation platform where teams can debug, test, and monitor Al app performance.
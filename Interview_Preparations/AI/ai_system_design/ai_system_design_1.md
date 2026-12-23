## How would you handle 1,000 simultaneous requests in your GenAI application?

I would design the application using a `horizontally scalable architecture` rather than handling all requests through a single FastAPI instance.

1. `Load Balancer`: I would place a load balancer in front of multiple FastAPI instances to distribute incoming requests.

2. `Horizontal Scaling`: I would deploy multiple FastAPI containers using Docker and Kubernetes, allowing additional instances to scale based on traffic.

3. `Asynchronous Processing`: I would use FastAPI's async capabilities so that requests waiting for LLM or database responses don't unnecessarily block other requests.

4. `LLM Rate Limiting`: Since LLM providers have API rate limits, I would implement request rate limiting, concurrency control and retry mechanisms with exponential backoff.

5. `Caching`: I would use Redis to cache frequently asked questions and their responses to reduce repeated LLM calls.

6. `Auto Scaling`: If traffic remains high, I would configure `Kubernetes` Horizontal Pod Autoscaler (HPA) and that qill automatically increases the number of FastAPI instances.

**Example**,` Assume we have 10 FastAPI instances. And we have received 1000 requests at a same time.`

With 10 instances:  Total available concurrent capacity = 100 requests.

`So The remaining 900 requests need a strategy.`

**Approach A: Queue the requests**

I would introduce a `message queue` such as Redis with Celery or RabbitMQ. The API immediately returns HTTP 202 Accepted with a job ID.

**Approach B: Return Server Overloaded Response**

Usally in Chatbots, user expects an immediate chatbot response. In that case, I would implement admission control and `reject excess requests gracefully`.

```py
 if active_requests >= MAX_REQUESTS:
        raise HTTPException(
            status_code=503,
            detail="Server is busy. Please try again later."
        )
```

----------------

## How would you send LLM-generated responses to the frontend? Would you send the raw LLM response directly?

I would `prefer Server-Sent Events (SSE)` for an interactive chatbot because it allows the backend to `stream` the generated response token by token instead of making the user wait for the complete response.

```py
from fastapi import FastAPI
from fastapi.responses import StreamingResponse # FASTApi Streaming

app = FastAPI()

async def generate_response(query):
    async for chunk in llm.astream(query): # astream() provides an asynchronous iterator
        yield f"data: {chunk.content}\n\n"

@app.get("/chat/stream")
async def chat(query: str):
    return StreamingResponse(
        generate_response(query),
        media_type="text/event-stream" # Create SSE
    )
```

**Frontend Side -**

```js
const eventSource = new EventSource(
  `/chat/stream?query=${encodeURIComponent(query)}`
);

eventSource.onmessage = (event) => {
  setResponse(prev => prev + event.data);
};

eventSource.onerror = () => {
  eventSource.close();
};
```

I `would not` blindly expose the raw LLM output to the frontend. I would introduce a `response-processing layer` in the backend.

**My processing steps would be:**

1. `Output validation`: Validate the response against the expected schema.
2. `Guardrails`: Check for unsafe or restricted content.
3. `Citation handling`: Attach document names, page numbers and source references used to generate the answer.
4. `Formatting`: Convert the response into a consistent structured format, such as JSON.
5. `Error handling`: Handle empty, incomplete or failed LLM responses.

--------

## How would you ingest 500 PDF documents into a vector database? How would you handle new or updated documents?

The interviewer is checking whether `you understand initial bulk ingestion, incremental ingestion and document update management`.

The best approach is to **implement an Incremental Document Ingestion Pipeline** rather than reprocessing all 500 PDFs every time.

### Scenario 1: Initial ingestion – 500 PDF documents

**Batch Processing** - For the initial ingestion, I would use a `batch-processing approach`. I would not process all documents in a single operation. I would divide them into smaller batches, for example, 50 documents per batch.

**For every PDF:**

1. Generate a unique document_id (UUID).
2. Calculate its `SHA-256 hash using the file's content`.
3. Store both in the document registry.
4. Process the PDF through extraction, Use RapidOCR for scanned PDFs, then chunking and embedding.
5. Store its chunks in Vector database with the same document_id in metadata.

### Scenario 2: A new PDF document arrives

Suppose the company adds a new document named HR_Policy_2026.pdf.

For this I would not re process all documents again. I would implement `incremental ingestion`.

1. Calculate its SHA-256 hash.
2. Compare it with existing hashes in the document registry.
3. If the hash already exists, the file content is identical, so skip duplicate ingestion.
4. If the hash doesn't exist, it's new content. Generate a new document ID and start ingestion.

### Scenario 3: An existing PDF gets updated

1. Calculate its new SHA-256 hash.
2. Compare it with the previously stored hash for that document ID.
3. If the hash is different, the document has changed.
4. Generate new chunks and embeddings.
5. `Replace the old chunks belonging to that document ID`.
6. Update the hash and document version in the registry.

-----------

## System Design: Agentic AI Ticket Booking & Trip Planning System

"Plan a 3-day trip from Delhi to Jaipur for two people. Find train tickets, a hotel within ₹5,000 per night, and places to visit. Book everything after showing me the options."

**High Level Design -**

```text
                         User
                           |
                           v
              React / Next.js Frontend
                           |
                           v
              FastAPI Backend / API Gateway
          Authentication · Request validation
          Session management · SSE streaming
                           |
                           v
              Agent Orchestration — LangGraph
                           |
                           v
                   Trip Planner Agent
                           |
            ---------------|---------------
            |              |              |
            v              v              v
      Transport         Hotel         Activity
        Agent           Agent           Agent
            |              |              |
            v              v              v
      Train · Flight    Hotel API     Maps · Weather
            |              |              |
            ---------------|---------------
                           |
                           v
                      Booking Agent
        Prepare the full plan and estimated budget
        Show it to the user and ask for approval
                           |
              ---------------|---------------
              |                              |
           Approved                    Reject / Modify
              |                              |
              v                              |
     Payment & Confirmation                  |
           (Payment Gateway)                 |
                                             |
              +------------------------------+
              |
              +----> back to parallel search


Data & Infrastructure, used by the API and the agents:
PostgreSQL · Redis · LangGraph Checkpointer · Logs / Monitoring
```

### This is Multi agent system

You can describe it as a `multi-agent system` where the Trip Planner Agent acts as the `supervisor/orchestrator`. It understands the user's request, breaks it into subtasks and delegates them to specialized agents

### Trip Planner Agent

This is the main agent responsible for understanding the user's request. It checks whether essential information is missing, asks follow-up questions, and creates a plan. And Create a structured information.

```json
trip_details = {
    "source": "Delhi",
    "destination": "Jaipur",
    "duration": 3,
    "travelers": 2,
    "transport": "train",
    "hotel_budget": 5000,
    "currency": "INR"
}
```

**The planner delegates tasks to specialized agents.**

`These agents can execute independent searches in parallel.`

**Transport Agent** - Call train, bus, flight api. Checks availability, timings and prices. Returns suitable options.

**Hotel Agent** - Searches hotels using location and budget. Checks availability, rating. Returns shortlisted options.

**Activity Agent** - Uses Maps API. Finds attractions and restaurants. Creates a day-wise itinerary.


### Booking Agent

This is responsible for coordinating actual reservations.

Receives the user's selected options. Rechecks availability and current prices. Requests user approval. Coordinates payment and booking confirmation. Handles failures, cancellation and refund workflows.

### LangGraph workflow

This is where `LangGraph` becomes particularly useful. I would model the application as a stateful graph.

```text
                    Start – User request
                             |
                             v
                     Trip Planner Node
                             |
                             v
                    Parallel Search Nodes
                             |
              ---------------|---------------
              |              |              |
              v              v              v
          Transport        Hotels       Activities
              |              |              |
              ---------------|---------------
                             |
                             v
                    Itinerary Generator
        Combine results and calculate estimated budget
                             |
                             v
              Display results and wait for approval
                             |
              ---------------|---------------
              |                              |
           Approved                    Reject / Modify
              |                              |
              v                              v
         Booking Node                  Replanning Node
              |                              |
              v                              |
        Confirmation                         |
                                             |
              +------------------------------+
              |
              +----> back to Parallel Search Nodes
```


**What are all Key components of LangGraph used here?**

- `State`: Store trip details, search results, selected options and booking status.
- `Conditional edges`: Decide whether to ask questions, search again, or proceed to booking.
- `Parallel execution`: Search transport, hotels and activities simultaneously.
- `Checkpointing`: Save workflow state so an interrupted trip-planning session can resume.
- `Human-in-the-loop`: Pause execution until the user approves booking or payment.
- `Error handling`: Retry transient failures or route to alternative options

### Complete Technology stack - 

| Layer               | Technology                   | Why?                                   |
| ------------------- | ---------------------------- | -------------------------------------- |
| Frontend            | React / Next.js              | Interactive chatbot and trip dashboard |
| Backend             | FastAPI                      | Async APIs and Python ecosystem        |
| Agent orchestration | LangGraph                    | Stateful, conditional workflows        |
| LLM integration     | LangChain                    | Model integration, prompts and tools   |
| LLM                 | GPT-4.1 / Llama              | Reasoning and structured output        |
| Primary database    | PostgreSQL                   | Users, trips and booking records       |
| Cache               | Redis                        | Sessions, caching and rate limiting    |
| External APIs       | Travel, hotel, Maps, payment | Real-time information and transactions |
| Monitoring          | LangSmith                    | Agent and tool execution tracing       |
| Deployment          | Docker + Kubernetes          | Containerization and scaling           |

### Production Considerations for an Agentic AI Ticket Booking System

### API Reliability

Our application depends on multiple external APIs. These services may be slow, unavailable or return errors.

**I would handle it:**

`Timeout`: Set a maximum response time for every external API.  
`Retry with exponential backoff`.  
`Circuit breake`r: If an API repeatedly fails, temporarily stop calling it and return a fallback response. Retry it later through a controlled recovery mechanism.  
`Logging and tracing`: Capture API name, response time, status code, retry count and correlation ID

### Duplicate Booking Prevention — Idempotency

**Problem**: Imagine the user clicks the "Book Ticket" button twice, or the frontend retries because it did not receive a response.

Without protection, the user might get charged twice or receive two booking.

**How I would handle it:**

I would `implement an idempotency key` for every booking or payment request.

The flow would be:

1. When the user confirms a booking, the frontend generates a unique request ID (UUID).
2. It sends that ID to FastAPI in an `Idempotency-Key header`.
3. The backend checks whether this request ID has already been processed.
4. If new request, the backend processes it.
5. If the request is same, the backend returns the existing booking result.

### Transaction Handling — Saga Pattern

**Problem**: Our trip booking involves multiple independent services. Train, Hotel, Payment etc.

Now we have a partially completed trip. We cannot assume all these external APIs support one common database transaction.

**How I would handle it:**

I would use the `Saga pattern`, because booking involves multiple independent services. Each successful operation would have a `corresponding compensating action`.

> *Saga is a distributed transaction management pattern used when a business process involves multiple independent services that cannot share one database transaction.*

The important concept is that every successful step should have a defined recovery or compensation strategy.

**How LangGraph helps**: I can implement each operation as a `graph node and use conditional edges` to handle success or failure. Checkpointing helps resume interrupted workflows.

### Application Security

**Problem**: We are handling user information, travel details, personal data and payment operations. We also expose an LLM that can invoke external tools.

I would `implement security at multiple layers`.

**Authentication and authorization** - I would implement JWT/OAuth2 authentication, Validate tokens, implement role-based access control,

**Secure API integration** -  HTTPS for communication and secure secrets management for API keys. Apply API rate limiting.

**Agent and tool security** - For Agentic AI, I would also restrict tool permissions, validate tool inputs and outputs using Pydantic schema, Guardrails to sanitize request and response. And require explicit human approval for sensitive operations such as booking and payment.

**Payment security** - Use a trusted payment gateway. Require explicit user confirmation before payment.

### Cost Optimization

**Problem**: Agentic AI applications can become expensive because every agent may make multiple LLM calls and tool invocations.

**How I would optimize it:**

**Model selection and routing** - I would use different models depending on task complexity.  
**Use Custom tools where possible** - Like for Calculate total pricing, generate Confirmed order summary. - that will save cost because of No LLm calls.  
**Caching** - I would use Redis to cache suitable search results.

### Evaluation and Monitoring

I would `evaluate` my application at three levels.

**A. LLM and agent evaluation**

1. `RAGAS`: Evaluate response quality, faithfulness, relevance and correctness, particularly if the agent uses RAG.

2. `LangSmith`: Trace the complete agent execution, including LLM calls, tool selection, tool inputs/outputs, execution time and errors. It also supports agent evaluation.

**B. Business evaluation**

- Successful booking percentage.
- Booking failure percentage.
- Payment success percentage.
- User satisfaction.

**C. Technical monitoring**

- `LangSmith`: Trace LLM calls, prompts, tool execution and agent workflows.
- `Prometheus`: Collect metrics such as API requests, errors and latency.
- `Grafana`: Visualize metrics and configure alerts.
- `Centralized logs`: Investigate failures using correlation IDs.

### Reliability and Performance Testing (Last step)

This is slightly different from monitoring. Monitoring tells us what is happening in production; testing helps us identify problems before users experience them.

**Performance testing** - I would use tools like `Locust` or `JMeter` to simulate concurrent users. I would measure API response time, CPU & Memory usage, DB query performance, LLM response latency.

**Reliability testing** - I would test `failure scenarios deliberately`. Like If train API goes down, Payment API timeout, user disconnect during booking, same booking request twice etc.

**Define service-level objectives (SLOs)** - Define `measurable targets with the business team`. For example:

Search API Latency - Under 2 seconds  
Backend availability - 99.9%  
Duplicate confirmed bookings - Zero

**Alerts and incident handling** - This helps the team identify and resolve issues proactively.

Configure alerts for payment failures, Increase api error rates, high api time, high cpu usage etc.

-------

## How will you test accuracy of your overall AI application ?

I would test the accuracy of the overall AI application at **three levels**:

1. **LLM response accuracy:** Use a predefined test dataset containing questions and expected answers. Evaluate correctness, relevance, faithfulness and hallucination using RAGAS.

2. **Agent accuracy:** Check whether the agent selects the correct tools, passes valid arguments, follows the expected workflow and completes the assigned task. Use LangSmith for 
tracing and evaluation.

3. **End-to-end accuracy:** Test complete business scenarios and verify the final outcome. For example, did the application find the correct ticket, respect the user's budget and successfully complete the booking?

I would automate these evaluations as regression tests and run them whenever I change the prompt, model or agent workflow.

**Interview takeaway:** RAGAS for answer quality, LangSmith for agent execution and tracing, and end-to-end test cases for overall business accuracy.

------

## What is forward propagation and back propagation? OR How training actually works?

**Forward propagation** is the process of `passing input data through neural network layers to generate predictions`.

We then `calculate the loss` by comparing predictions with actual values. That is called **Loss Calculation**.

**Backpropagation** is Learning from mistakes. It looks backwards through its calculations to determine which internal weights contributed to the error.

**Weight update** – `Improving the network`: The network has internal values called weights. An optimizer adjusts these weights based on the gradients calculated during backpropagation.

**Lifecyle**

```
Forward Propagation (Feed training data into the neural network and generate predictions.)

Loss Calculation (Compare predicted output with actual output)

Backpropagation (Calculate gradients for the network's weights.)

Optimizer / Weight Update (Update weights to reduce the loss.)

Repeat (Continue for multiple training iterations until the model learns)
```

**Example -**

1. You send a CAT picture into neural networks. Network process it and generate output.
2. Network predict - This is DOG. Score = 80%, So that is Incorrect prediction.
3. We know the actual answer is Cat. But the network predicted Dog. So we compare results.
4. We train again to model based on errors. And now prediction is Cat (65%)
5. After more traning - CAT (95%)
6. So this procedd repeat until Model understand correctly.

---------
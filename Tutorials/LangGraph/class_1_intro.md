## What is LangGraph?

**LangGraph is a framework for building stateful, multi-step AI applications where the execution flow is controlled through a graph.**

In simple terms, it allows us to define:

- **Nodes:** Individual steps or operations.
- **Edges:** Connections that define which step runs next.
- **State:** Shared information that moves through the workflow.
- **Conditional edges:** Decisions that determine which path the workflow should follow.
- **Loops:** Ability to repeat steps until a condition is satisfied.

Imagine an AI application that needs to:

1. Receive a user's question.
2. Retrieve relevant documents.
3. Generate an answer.
4. Check whether the answer is sufficient.
5. If not, retrieve more information and try again.
6. Return the final answer.

**The important idea:** LangGraph gives us more control over how an AI application executes multiple steps, makes decisions, maintains state and handles repeated operations.

---------------

## LangGraph vs LangChain

They are related, but they solve different problems.

Think of it this way:

- **LangChain:** Helps us build AI application components and connect them together.
- **LangGraph:** Helps us control how those components execute, make decisions, and move between steps.

Let's compare them.

| Area                | LangChain                                     | LangGraph                                 |
| ------------------- | --------------------------------------------- | ----------------------------------------- |
| Primary purpose     | Build LLM applications and agents             | Orchestrate stateful workflows and agents |
| Execution           | Chains and prebuilt agent patterns            | Graph-based execution                     |
| Workflow            | Often straightforward sequences               | Sequences, branches and loops             |
| State management    | Depends on the components and memory approach | Shared graph state                        |
| Conditional routing | Can be implemented in application logic       | Built into graph structure                |
| Human approval      | Requires additional workflow handling         | Supports interruption and resumption      |

--------

## Can we build our existing RAG application using LangGraph?

**Yes, absolutely.** In fact, this will be a very good practical exercise.

Remember our existing RAG application:

- Five research-paper PDFs.
- Document chunking and embeddings.
- FAISS vector database.
- Ollama embedding model: `nomic-embed-text:v1.5`.
- Chat model: `llama3.1:8b`.
- MMR retrieval.
- Conversational memory.
- RAGAS evaluation.

We don't need to throw away these components.

We can retain most of the existing implementation and change how the query-processing workflow is orchestrated.

### Existing RAG application (simplified)

We have sequential flow with Langchain.

```
User question > retriever > LLM > answer
```

### **Same RAG application using LangGraph**

We can organize the workflow into graph nodes:

```text
START – User Question
        |
        v
Node 1 – Retrieve Documents (MMR + FAISS)
        |
        v
Node 2 – Generate Answer (Ollama LLM)
        |
        v
Node 3 – Check Answer (Is the answer sufficient?)
        |
   -----|-----
   |         |
  Yes        No
   |         |
   v         v
Final     Retry Retrieval
Answer        |
              |
              +----> back to Node 1
```

### **What actually changes?**

| Component         | Existing RAG                       | LangGraph RAG                        |
| ----------------- | ---------------------------------- | ------------------------------------ |
| PDF indexing      | Same                               | Same                                 |
| Chunking          | Same                               | Same                                 |
| Embeddings        | Same                               | Same                                 |
| FAISS             | Same                               | Same                                 |
| MMR retrieval     | Same logic                         | Called inside a graph node           |
| LLM               | Same                               | Called inside a graph node           |
| Workflow control  | Python function/chain flow         | Nodes and edges                      |
| State             | Conversation memory implementation | Shared graph state and checkpointing |
| Conditional retry | Additional custom logic            | Conditional graph edges              |

So, the main difference is **workflow orchestration**, not the underlying RAG technology.

-------

## **4. Who created LangGraph?**

LangGraph was created and developed by **LangChain Inc.**, the company behind LangChain.

LangGraph was launched in early 2024 to provide more control over complex, stateful AI workflows.

-------------

## Why was LangGraph introduced? – Key Challenges

As AI applications became more complex, developers faced challenges in managing workflows using simple sequential chains.

**1. Complex Conditional Workflows**

Applications needed multiple execution paths based on conditions or LLM decisions. For example, answer directly for general questions or retrieve documents for RAG-related questions, rewrite question if context is not complete.

**2. Loops and Repeated Execution**

AI agents needed to repeat operations when results were insufficient. For example, retrieve documents, generate an answer, validate it and retry if necessary.

**3. State Management**

Complex workflows needed to maintain shared information across multiple steps, such as user queries, conversation history, retrieved documents, tool results and previous responses.

**4. Human Approval and Interruption**

Some AI operations required human approval before proceeding. For example, an AI agent processing a refund should pause, wait for approval and resume execution afterward.

**5. Reliability and Long-Running Workflows**

Developers needed persistence, checkpoints and recovery mechanisms to handle failures and resume workflows without restarting the entire process.

------------

## LangGraph Architecture

Before writing code, let's understand the basic architecture.

### What is a Graph in LangGraph?

A graph is a structure that represents how different operations are connected and how information flows between them.

In LangGraph, a workflow consists of three fundamental building blocks:

1. **Nodes:** Individual operations performed by the application.
2. **Edges:** Connections that determine which node executes next.
3. **State:** Shared information that nodes read and update during execution.

Let's take a simple **example with two actual nodes**, so you can clearly understand how execution moves from one node to another.

## Install LangGraph

```
pip install -U langgraph
```

## langGraph Code - Nodes and edges

```py
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# Step 1: Define shared state
class GreetingState(TypedDict):
    name: str
    message: str

# Step 2: Define Node 1
def generate_greeting(state: GreetingState):
    return {
        "message": f"Hello {state['name']}!"
    }

# Step 3: Define Node 2
def add_closing_message(state: GreetingState):
    return {
        "message": state["message"] + " Have a great day!"
    }

# Step 4: Create graph
builder = StateGraph(GreetingState)

# Step 5: Register nodes
builder.add_node("node1", generate_greeting)
builder.add_node("node2", add_closing_message)

# Step 6: Define edges
builder.add_edge(START, "node1")
builder.add_edge("node1", "node2")
builder.add_edge("node2", END)

# Step 7: Compile graph
graph = builder.compile()

# Step 8: Execute graph
result = graph.invoke({
    "name": "Mohit",
    "message": ""
})

print(result)

{
    'name': 'Mohit',
    'message': 'Hello Mohit! Have a great day!'
}
```

### Understand each component

| Component | Meaning                  | In our example             |
| --------- | ------------------------ | -------------------------- |
| START     | Entry point of the graph | Workflow begins            |
| Node 1    | First operation          | Generate greeting          |
| Edge 1    | Connection               | START → Node 1             |
| Node 2    | Second operation         | Add closing message        |
| Edge 2    | Connection               | Node 1 → Node 2            |
| Edge 3    | Connection               | Node 2 → END               |
| END       | Exit point               | Workflow finishes          |
| State     | Shared data              | Name and generated message |

------

## How to Create and Configure a Graph in LangGraph

There are **6 main steps** to create and execute a graph.

| Step | Method / Component        | Purpose                                               |
| ---- | ------------------------- | ----------------------------------------------------- |
| 1    | `StateGraph()`            | Create a graph builder and define its state structure |
| 2    | `add_node()`              | Register operations (nodes)                           |
| 3    | `add_edge()`              | Connect nodes and define execution flow               |
| 4    | `add_conditional_edges()` | Configure conditional routing, when needed            |
| 5    | `compile()`               | Build the executable graph                            |
| 6    | `invoke()`                | Execute the graph with input data                     |

--------

# Graph Execution and Control Flow

## Sequential Workflow

`A sequential workflow` means executing multiple nodes `one after another` in a predefined order.

The next node executes only after the previous node completes.

```
Start -> Node 1 (receive product and quantity) -> Node 2 (Calculate amount) -> Node 3 (Generate result) -> End
```

## Conditional edges

Conditional edges allow LangGraph to decide which node should execute next based on the current state.

For example, in an order-processing system:
- If the product is in stock → Confirm the order.
- If the product is out of stock → Reject the order.

```py
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# 2. Define Nodes
def check_stock(state: OrderState):
def confirm_order(state: OrderState):
def reject_order(state: OrderState):


# 3. Define Routing Function
def decide_next_step(state: OrderState):
    if state["stock_available"]:
        return "confirm"
    return "reject"

# 4. Create Graph
builder = StateGraph(OrderState)

builder.add_node("check_stock", check_stock)
builder.add_node("confirm_order", confirm_order)
builder.add_node("reject_order", reject_order)

# 5. Define Edges
builder.add_edge(START, "check_stock")

builder.add_conditional_edges(
    "check_stock",
    decide_next_step, # Function that decides the next path
    {                 # Connects the function's return value to the actual node
        "confirm": "confirm_order",
        "reject": "reject_order"
    }
)

builder.add_edge("confirm_order", END)
builder.add_edge("reject_order", END)
```

## Branching in LangGraph

Branching means `splitting a workflow into multiple execution` paths based on a condition or decision.

In LangGraph, branching is commonly implemented using **conditional edges**.

For example, in a RAG application:

- If retrieved documents are relevant → Generate an answer.
- If retrieved documents are not relevant → Rewrite the query.

-----

## Loops and Cycles in LangGraph

In a normal sequential workflow, execution moves forward from one node to another until it reaches END.

But sometimes, a `workflow needs to repeat an operation` until a particular condition is satisfied.

**Loops allow a graph to revisit previously executed nodes instead of always moving forward.**

```py
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# 2. Define Nodes

def retrieve_documents(state: RAGState):
def check_relevance(state: RAGState):
def rewrite_query(state: RAGState):
def generate_answer(state: RAGState):

# 3. Define Routing Functions

def decide_next_step(state: RAGState):

    if state["relevant"]:
        return "generate"

    if state["attempts"] >= 3:
        return "generate"

    return "rewrite"


# 4. Create Graph
builder = StateGraph(RAGState)

builder.add_node("retrieve_documents", retrieve_documents)
builder.add_node("check_relevance", check_relevance)
builder.add_node("rewrite_query", rewrite_query)
builder.add_node("generate_answer", generate_answer)

# 5. Define Edges
builder.add_edge(START, "retrieve_documents")
builder.add_edge("retrieve_documents", "check_relevance")

builder.add_conditional_edges(
    "check_relevance",
    decide_next_step,
    {
        "generate": "generate_answer",
        "rewrite": "rewrite_query"
    }
)

# Connect rewrite node back to retrieval
builder.add_edge("rewrite_query", "retrieve_documents") # this line create loop.
builder.add_edge("generate_answer", END)

# 6. Compile
graph = builder.compile()

# 7. Execute
result = graph.invoke({
    "question": "Explain attention mechanism",
    "documents": [],
    "relevant": False,
    "attempts": 0,
    "answer": ""
})

print(result)
```

### How do we prevent an infinite loop?**

We maintain an `attempts` counter and check it in the routing function:

```py
if state["attempts"] >= 3:    return "generate"
```

----

## Reducers in LangGraph

In LangGraph, nodes read and update shared state.

Normally, when a node returns an updated value for a state field, that value **replaces the existing value**.

But what happens when multiple nodes need to update the same state field, and we want to combine their results instead of replacing the existing value?

This is where **Reducers** come into the picture.

A reducer defines how LangGraph should `combine new state updates` with existing state values.

```py
import operator
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END

# 1. Define State with Reducer
# operator.add: Defines how updates are combined  
class DocumentState(TypedDict):
    documents: Annotated[list, operator.add]

# 2. Define Nodes
def process_pdf1(state: DocumentState):
    return {
        "documents": ["Attention paper"]
    }

def process_pdf2(state: DocumentState):
    return {
        "documents": ["BERT paper"]
    }

# 3. Create Graph
builder = StateGraph(DocumentState)

builder.add_node("process_pdf1", process_pdf1)
builder.add_node("process_pdf2", process_pdf2)

# 4. Define Edges (Both nodes are connected with START)
builder.add_edge(START, "process_pdf1")
builder.add_edge(START, "process_pdf2")

builder.add_edge("process_pdf1", END)
builder.add_edge("process_pdf2", END)

# 5. Compile
graph = builder.compile()

# 6. Execute
result = graph.invoke({
    "documents": []
})

print(result)
```

**Expected output:**

```
{
    'documents': [
        'Attention paper',
        'BERT paper'
    ]
}
```

Reducers are not limited to lists. You can define custom functions for other state-update behaviours too.

----

## What is Parallel Execution?

**Parallel execution allows multiple nodes to execute in the same graph step.**

For example, when processing multiple research papers in your RAG application:

- Node 1 extracts information from the Attention paper.
- Node 2 extracts information from the BERT paper.
- Both tasks can run independently.
- Their results are combined into the shared state.

```
          ┌→ Node A ─┐
START ────┤          ├→ END
          └→ Node B ─┘
```

```py
import operator
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END

# 2. Define Nodes
def process_pdf1(state: DocumentState):
def process_pdf2(state: DocumentState):

def combine_results(state: DocumentState):
    documents = state["documents"]
    return {
        "summary": f"Processed {len(documents)} documents"
    }

# 3. Create Graph
builder = StateGraph(DocumentState)

builder.add_node("process_pdf1", process_pdf1)
builder.add_node("process_pdf2", process_pdf2)
builder.add_node("combine_results", combine_results)

# 4. Define Edges

# Start both processing nodes in parellel
builder.add_edge(START, "process_pdf1")
builder.add_edge(START, "process_pdf2")

# Wait for both nodes before combining results
builder.add_edge(
    ["process_pdf1", "process_pdf2"],
    "combine_results"
)

builder.add_edge("combine_results", END)
```

## Streaming in LangGraph

**Streaming allows us to receive updates from a graph during its execution or to see intermediate results, instead of waiting for the complete workflow to finish.**

```py
# 5. Compile
graph = builder.compile()

# 6. Execute using Streaming
for chunk in graph.stream(
    {
        "question": "What is attention mechanism?",
        "documents": [],
        "answer": ""
    },
    stream_mode="updates"
):
    print(chunk)
```

### Important Streaming Modes

| Mode       | Purpose                                          |
| ---------- | ------------------------------------------------ |
| `updates`  | Returns state updates from individual nodes      |
| `values`   | Returns the complete state after each graph step |
| `messages` | Streams LLM message/token output                 |
| `custom`   | Streams custom data emitted by nodes             |
| `debug`    | Provides detailed execution information          |

----------

# State in LangGraph

In LangGraph, State behaves like a shared state object that is `available throughout the graph execution`.

LangGraph State is not a global variable. It is managed by the LangGraph `execution engine` and passed to nodes automatically.

## State Schema in LangGraph

`State Schema` defines the structure of data that flows between nodes in a graph. LangGraph supports different ways to define state schemas `TypeDict` and `Pydantic`.

### How do we define State?

**Defining State -**

```py
class RAGState(TypedDict):
    question: str
    documents: list
    answer: str

builder = StateGraph(RAGState)
```

LangGraph takes this input like below and uses it as the initial state for that graph execution.

```py
result = graph.invoke({
    "question": "What is attention mechanism?",
    "documents": [],
    "answer": ""
})
```

By default, during a normal invoke() execution, LangGraph manages or store the current state in the **running Python process**.

If you want to preserve state across separate invocations, you need **Checkpointing**.

## State Updates in LangGraph

By default, LangGraph updates only the fields returned by the node and preserves the other existing fields.  
A node can update more than one field at a time.  

--------

## Messages State in LangGraph

When building conversational AI applications, we also need to maintain a conversation history and that is done using `MessageState` in LangGraph.

Messages State provides a convenient way to maintain conversational messages within a LangGraph workflow.

LangGraph provides a `built-in state schema called MessagesState`. It contains a messages field, which stores a list of conversational messages.

```py
from langgraph.graph import MessagesState

# Conceptually, its structure looks like:

{
    "messages": [
        HumanMessage(content="What is LangGraph?"),
        AIMessage(content="LangGraph is a framework...")
    ]
}
```

```py
from langgraph.graph import StateGraph, START, END, MessagesState
from langchain_core.messages import HumanMessage, AIMessage

# 1. Define Nodes

def receive_message(state: MessagesState):
    return {}


def generate_response(state: MessagesState):
    return {
        "messages": [
            AIMessage(
                content="LangGraph helps build stateful AI workflows."
            )
        ]
    }


# 2. Create Graph with MessageState
builder = StateGraph(MessagesState)

#3 add nodes and edges

# 4. Compile
graph = builder.compile()

# 5. Execute
result = graph.invoke({
    "messages": [
        HumanMessage(content="What is LangGraph?")
    ]
})
# 6. Print Conversation
for message in result["messages"]:
    print(type(message).__name__, ":", message.content)
```

## How does MessagesState work internally?

MessagesState uses the `add_messages` reducer. It allows LangGraph to append new messages to the existing conversation.

## Custom State with MessagesState

You can extend MessagesState using TypedDict.

```py
class RAGState(MessagesState): # inherit from MessageState
    question: str
    documents: list[str]
    answer: str
```

## How to limit messages Count in MessageState

MessagesState does not automatically limit the conversation to the last N messages. By default, it keeps accumulating messages as nodes return updates.

To implement limit, we need to use `message-management strategy`. LangGraph provides flexibility to do this.

### Option 1: Custom message trimming

use LangGraph's `trim_messages` utility.

```py
from langchain_core.messages import trim_messages

messages = trim_messages(
    state["messages"],
    max_tokens=1000,
    token_counter=len,
    strategy="last", # Keeps the latest messages.    
    allow_partial=False # Avoids partially retaining a message.
)
```

### Option 2: Custom message management inside a node

```py
def manage_messages(state: MessagesState):
    recent_messages = state["messages"][-5:]
    return {
        "messages": recent_messages
    }
```

--------------

# Human Interaction

This section focuses on how humans can participate in an AI workflow.

| Topic                               | What it covers                                                       |
| ----------------------------------- | -------------------------------------------------------------------- |
| **Human-in-the-Loop (HITL)**    | A design pattern. Check How human participates in an AI workflow to review, approve, reject, or modify AI decisions.          |
| **Interrupts**                  | Interrupts provide the mechanism to pause execution using `interrupt()`.                    |
| **Resume Execution**            | Continuing a previously paused graph after receiving human input. using `Command(resume=...)`.            |
| **Human Approval and Feedback** | How to handle approval, rejection, and human-provided modifications. |

Human interaction `isn't limited to yes/no` approval. A human might also modify an AI-generated answer or provide additional information.

**HITL** Example: An AI generates a payment request, but a human must approve it before the payment is processed.

### Code 

```py
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

# 1. Define state
class PaymentState(TypedDict):
    amount: int
    payment_details: str
    approved: bool

# 2. AI generates payment request
def generate_payment(state: PaymentState):
    return {"payment_details": f"Payment of Rs. {state['amount']} to ABC Company"}

# 3. Ask human for approval
# interrupt - sends information from the graph to the external human-interaction layer
def ask_approval(state: PaymentState):
    approval = interrupt({
        "message": "Do you approve this payment?",
        "payment": state["payment_details"]
    })
    return {"approved": approval}

# 4. Check approval
def check_approval(state: PaymentState):
    if state["approved"]:
        return "process"
    return "cancel"

# 5. Process payment
def process_payment(state: PaymentState):
# 6. Cancel payment
def cancel_payment(state: PaymentState):

# 7. Build graph
builder = StateGraph(PaymentState)

builder.add_node("generate_payment", generate_payment)
builder.add_node("ask_approval", ask_approval)
builder.add_node("process_payment", process_payment)
builder.add_node("cancel_payment", cancel_payment)

builder.add_edge(START, "generate_payment")
builder.add_edge("generate_payment", "ask_approval")

builder.add_conditional_edges(
    "ask_approval",
    check_approval,
    {
        "process": "process_payment",
        "cancel": "cancel_payment"
    }
)

builder.add_edge("process_payment", END)
builder.add_edge("cancel_payment", END)

# 8. Compile with checkpointer
graph = builder.compile(checkpointer=InMemorySaver())

config = {
    "configurable": {"thread_id": "payment-101"}
}

# 9. Start execution
graph.invoke(
    {"amount": 5000},
    config=config
)

# You can get the message returned by interrupt() from the result of the first invoke() call.
# Display the interrupt message
for item in result["__interrupt__"]:
    print(item.value["message"])
    print(item.value["payment"])

# 10. Get human approval
user_input = input("Enter yes/no: ").strip().lower()

# 11. Resume execution
graph.invoke(
    Command(resume=(user_input == "yes")),
    config=config
)
```

**What is config in invoke()?**

This configuration tells LangGraph which conversation or workflow execution it should work with.

`configurable`: Holds runtime configuration values.  
`thread_id`: Identifies a particular workflow execution.  
`"payment-101"`: A unique ID for this payment workflow.

When you use a `checkpointer  (InMemorySaver)`, LangGraph uses this `thread_id` to save and retrieve the correct graph state.

**Why use Checkpoint Memory?**

The checkpointer (InMemorySaver) is what `enables state recovery between the two invoke() calls`. Without a checkpointer, LangGraph cannot resume this interrupted execution.

-----------

# LLM Integration in LangGraph

## LLM invoke

Creating Nodes, Edges and graph are same as above. Simply create ChatOllama Model and invoke call.

```py
# 1.  Initialize LLM
llm = ChatOllama(
    model="llama3.1:8b",
    temperature=0.3
)
# 2. Create graph node
def generate_answer(state: ChatState):
    response = llm.invoke(state["question"]) # Call LLM
    return {
        "answer": response.content
    }

```

## Prompt Integration

```py
# 3. Create prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an experienced Python and AI tutor. Explain concepts in simple English with practical examples."),
    ("human", "{question}")
])
# 4. Create graph node
def generate_answer(state: ChatState):
    # Prepare prompt with user input
    messages = prompt.format_messages(
        question=state["question"]
    )
    # Send formatted prompt to LLM
    response = llm.invoke(messages)

    return {
        "answer": response.content
    }
```

## Tool Integration

```py
# 1. Define graph state
class WeatherState(TypedDict):
    city: str
    weather: str

# 2. Create a tool
@tool
def get_weather(city: str) -> str:
    """Get current weather information for a city."""
    return f"The weather in {city} is 28°C and sunny."

# 3. Create graph node
def weather_node(state: WeatherState):

    # Invoke the tool
    result = get_weather.invoke({
        "city": state["city"]
    })
    return {
        "weather": result
    }
```

## Tool Calling

Tool Calling means `allowing an LLM to decide` which tool to use and what arguments to pass based on the user's request.

In previous code we called tool manually within Node like > get_weather.invoke({"city": "Delhi"})

```py
# Tool Calling required Modules - 

from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition
```

```py
# Create 2 tools 
tools = [get_weather, multiply]
llm_with_tools = llm.bind_tools(tools) # bind with llm

# 3. Define LLM node
def assistant(state: MessagesState):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}

# 4. Build graph
builder = StateGraph(MessagesState)

builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools)) # ToolNode - Executes the requested tool.

builder.add_edge(START, "assistant")
builder.add_conditional_edges(
    "assistant",
    tools_condition # Checks whether the LLM requested a tool.
)
builder.add_edge("tools", "assistant")
```
Note: We don't explicitly add an edge to END because `tools_condition already handles the routing to END`.
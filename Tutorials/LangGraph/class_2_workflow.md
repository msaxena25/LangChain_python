# Workflow in LangGraph

## What is a Workflow?

A workflow is a `sequence of predefined steps` or operations designed to complete a particular task.

Each step performs a specific responsibility, and the output of one step can become the input for the next step.

## What is a Workflow in LangGraph?

In LangGraph, a workflow is a graph-based execution process where we define Nodes, Edges, State & Conditional Edges.

## Lets understand Common AI workflow design patterns

These patterns are also frequently discussed in AI/Agent interviews.

**Prompt Chaining**: Divide a complex task into smaller steps, where the output of one LLM call becomes the input of the next LLM call.

**Routing**: Analyze the user's request and direct it to the appropriate workflow based on its category or requirement. Ex: Billing question → Billing support.

**Parallelization**:  Execute multiple independent tasks simultaneously and combine their results.

**Orchestrator-Workers**: A central LLM (orchestrator) analyzes a complex task, divides it into smaller tasks, and assigns them to specialized workers.

Unlike simple parallelization, the tasks can be dynamically determined by the orchestrator.

Example: Travel planning assistant

User asks: "Plan a 5-day trip to Singapore."

The orchestrator divides the task:
- Hotel worker → Finds suitable hotels.
- Flight worker → Searches flights.
- Activity worker → Finds tourist attractions.
- Budget worker → Estimates the total cost.

The orchestrator then combines the results into one travel plan.

**Evaluator-Optimizer**: One LLM generates an output, another evaluation step checks its quality, and the output is improved if it doesn't meet the required criteria.


## What is the difference between a LangChain and LangGraph workflow?

This is an important interview question.

| LangChain                                            | LangGraph                                                                    |
| ---------------------------------------------------- | ---------------------------------------------------------------------------- |
| Commonly uses chains and LCEL to connect operations. | Uses nodes, edges and state to define graph execution.                       |
| Suitable for straightforward, predefined sequences.  | Suitable for complex workflows with branching, loops and parallel execution. |
| Supports LLMs, prompts, retrievers and tools.        | Supports these components with explicit workflow control.                    |
| Can build chains and agents.                         | Can build stateful, controllable agent workflows.                            |

------

# LangGraph Execution Model

LangGraph's execution model is `inspired by Google's Pregel programming model`, which is based on the Bulk Synchronous Parallel (BSP) processing approach.

In simple words, LangGraph executes a graph in a sequence of coordinated steps called **super-steps**. During each super-step, one or more nodes can execute, update the shared state, and pass updates to the next step.

An `execution model` defines how a system runs tasks, in what order, and how it manages data and communication between tasks.

In LangGraph:
- Nodes represent tasks.
- Edges define how execution moves between nodes.
- State carries shared data between nodes.

It divides graph execution into multiple super-steps, and each super-step has **three phases: Plan, Execution, and Update**.

`During Plan`, LangGraph identifies the nodes that are ready to execute.  
`During Execution`, those nodes run, potentially in parallel.  
`During Update`, their outputs are applied to the shared state. This cycle continues until the graph completes.

-------

## What is an Agentic Workflow?

An Agentic Workflow is an AI workflow in which an LLM can make decisions dynamically, choose appropriate tools, execute actions, observe their results, and decide what to do next to achieve a goal.

LangGraph `uses an agent loop` to implement this workflow.

```text
User Input
    |
    v
LLM / Assistant Node
    |
    v
Conditional Routing
    |
    |--------------------------|
    |                          |
Tool call                 No tool call
    |                          |
    v                          v
Tool Node                    END
    |
    v
Tool Result
    |
    +----> back to LLM / Assistant Node
```

### Important Component of Agentic workflow

LLM, bind_tools, tools_condition, ToolNode, Loop, End.

## Tool Calling vs Agentic workflow

**Tool Calling**: We learned how the LLM selects and requests tools.  
**Agentic Workflow**: We combine tool calling, tool execution, result observation, and repeated LLM decisions to achieve a goal.

------------

## What is Agent Routing?

Agent Routing is a mechanism in which an AI application decides which agent, tool, or workflow should handle a particular user request.

LangGraph provides `add_conditional_edges()` to implement routing. 

There are two common approaches:

**A. Rule-based routing**

The developer defines routing conditions. If request contains order related item -> go to Order agent.

**B. LLM-based routing**

An LLM analyzes the user request and dynamically selects the appropriate agent.

----------------

## Can you build an AI application using only LangGraph?

Yes, it is possible to build an AI application using LangGraph alone because it supports ordinary Python functions and can integrate with external APIs and libraries. 

However, LangChain and LangGraph are often used together. 

LangChain provides `reusable building blocks` such as LLM integrations, prompts, tools, document loaders and retrievers, whereas LangGraph `manages the overall execution flow` using nodes, edges, state, conditional routing and loops. 

Together, they help us build complex AI applications such as RAG systems and agentic workflows.

------------

# SubGraph in LangGraph

## Why do we need Subgraphs?

Suppose we build a large AI application with 20–30 nodes.

If everything is placed in one graph:
- The graph becomes difficult to understand.
- Debugging becomes harder.
- Reusing functionality becomes difficult.
- Maintaining the application becomes complicated.

Subgraphs solve this by dividing a large graph into smaller, reusable graphs.

A Subgraph is `a graph that is used as a node` inside another graph (parent graph).

```py
# Build child graph for Order Processing
order_builder = StateGraph(OrderState)
# Compile child graph
order_subgraph = order_builder.compile()

# Build parent graph
parent_builder = StateGraph(ParentState)
# Register compiled subgraph as a node
parent_builder.add_node("order_subgraph", order_subgraph)
```

------

# Multi-Agent System in LangGraph

A Multi-Agent System is an architecture in which **multiple specialized AI agents work together to accomplish a common goal.**

Each agent has its own responsibility, instructions, tools and sometimes its own memory or workflow.

Instead of asking one agent to handle everything, we divide the work among multiple agents.

## Common Multi-Agent Architecture Patterns 

### A. Supervisor Pattern

One central agent called supervisor agent controls and delegates work to other agents. Supervisor can receive results and decide what happens next.

```
Supervisor Agent
Agent 1
Agent 2
```

### B. Sequential / Pipeline Pattern

Agents execute one after another. The output of one agent becomes the input of the next.

```
Research Agent -> Writing Agent -> Review Agent -> Final Output
```
### C. Parallel Pattern

Multiple agents execute independent tasks at the same time, and their outputs are combined.

```
Research Agent
Analysis Agent
Review Agent
Combine Results
```

In LangGraph, we can implement multi-agent systems using nodes, conditional edges, shared state and subgraphs. Common patterns include Supervisor, Sequential and Parallel architectures.

------

# Functional API in LangGraph

The Functional API allows us to `build LangGraph workflows using ordinary Python functions` and decorators instead of explicitly defining a graph with nodes and edges.

It provides two important decorators:

- `@entrypoint` – Defines the starting point of a workflow.
- `@task` – Defines an individual task within the workflow.

Using Graph API, we create a StateGraph, register nodes, define edges and compile it.

Using Functional API, we can write ordinary Python functions and call them in sequence.

```py
from langgraph.func import entrypoint, task
from langgraph.checkpoint.memory import InMemorySaver

# Task 1: Fetch customer details
@task
def fetch_customer(customer_id: int):

# Task 2: Generate response
@task
def generate_response(customer):

# Main workflow with checkpointer
@entrypoint(checkpointer=InMemorySaver())
def customer_support(customer_id: int):
    customer = fetch_customer(customer_id).result()
    answer = generate_response(customer).result()
    return answer

# Execute workflow
result = customer_support.invoke(
    101,
    config={"configurable": {"thread_id": "customer-101"}}
)

print(result)
```

## When should we use which API?

### Use Graph API when:
- You need complex conditional routing.
- You have multiple agents.
- You need explicit branching and cycles.
- You want to visualize the graph structure.
- You need complex human-in-the-loop workflows.

### Use Functional API when:
- Your workflow is naturally sequential.
- You prefer normal Python control flow.
- You want to reuse existing Python functions.
- You want task-level persistence and recovery without explicitly designing every graph edge.
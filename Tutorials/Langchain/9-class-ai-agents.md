# What is difference between Agent and AI Agent?

### Agent

The terms `Agent and AI Agent are closely related`, but they are not exactly the same.

An agent is a system that observes its environment, makes decisions, and performs actions to achieve a goal. An agent doesn't necessarily need AI.

**Example** - A thermostat observe room temperature. Compare it with desired temp and Can turn off / on heating or cooling.

These are geenrally called a `rule-based agent`, not an AI agent.

### AI Agent

An AI Agent is an agent that uses AI (like LLM) to reason, make decisions, select tools, and perform actions to achieve a goal.

**Example**: An AI travel-booking agent. AI Agent can understand User query, identify required information, can search flight, compare price and timings, ask user for confirmation and book selected flight.

---

# Agent and AgentExecutor

**Notes** - Creating seperate Agent and AgentExecutor is older approach of Langchain 0.X Versions, while modern LangChain provides a higher-level API named `create_agent()`.  We will learn both one by one.

## 1. What is an Agent?

An Agent is the `decision-making component.` It uses an LLM to decide which tool to call, what arguments to provide, or whether it has enough information to return a final answer.

For example, your student scholarship system has two tools:

- `grade_calculator`
- `scholarship_calculator`

## 2. What is AgentExecutor?

`AgentExecutor` is the execution loop manager that manages, runs entire loop cycle - `Thought–Action–Observation`.

## 3. Key differences

| Feature                             | Agent                      | AgentExecutor                          |
| ----------------------------------- | -------------------------- | -------------------------------------- |
| Main role                           | Decide what to do          | Run the decisions                      |
| Selects tools                       | Yes, through the LLM       | Executes the selected tools            |
| Executes tools                      | Not by itself              | Yes                                    |
| Manages the action-observation loop | Defines the next action    | Runs the loop                          |
| Stops the process                   | Can request a final answer | Handles stopping conditions and limits |

------

## Agent and AgentExecutor cycle

Step 1: User submits a query.  
Step 2: AgentExecutor prepares the input based on query and available conversation and send to agent.  
Step 3: Agent decides what to do. If a tool is needed, it returns an action containing the tool name and its input.  
Step 4: The executor identifies the requested tool and executes it.  
Step 5: Tool result becomes the observation.  
Step 6: Executor records the intermediate step means conversations.  
Step 7: The cycle repeats. Agent again receives updated context and decide what to do next. It may call another tool, or decide that it has enough information to answer.  
Step 8: The agent returns the final answer.  

-------

# ReAct Design Pattern

ReAct Design pattern works on cycle - `Thought → Action → Observation → Repeat → Final Answer`

**ReAct combines two capabilities:**

- `Reasoning`: The LLM decides what information it needs and what to do next.
- `Acting`: The system uses tools to obtain information or perform actions.

## Thought–Action–Observation loop

1. `Thought`: The LLM decides what information it needs or what to do next.
2. `Action`: The agent requests a tool, and the application executes it.
3. `Observation`: The tool's result is returned to the LLM so it can decide the next step.

--------

# Create First AI Agent 

We have 2 methods to create tradtional AI Agents. You can find full code in below file.

**Full Code file path** = Langchain_Code\6-agents\1_ai_agents.py

## Method - create_react_agent

Creates a `classic text-based ReAct agent` that follows the `Thought → Action → Input → Observation` format to decide which tool to use and when to return the final answer.

## Method - create_tool_calling_agent

Creates an agent that uses the chat model's `native tool-calling capability` to request tools through structured tool calls, rather than generating the classic text-based ReAct format.

----------

## What is Public Prompt hwchase17/react?

`hwchase17/react` this is a publicly shared, classic ReAct prompt template available through LangChain Hub. It defines the instructions and format for tool usage, including Thought, Action, Action Input, Observation, and Final Answer.

**How to load this public prompt?**

```py
from langsmith import Client
prompt = Client().pull_prompt(
    "hwchase17/react",
    dangerously_pull_public_prompt=True,
)
```

**Below older way is deprecated now.**

```py
from langchain_classic import hub
prompt = hub.pull("hwchase17/react")

hub.pull is deprecated. Call the LangSmith client directly, which is the function that actually accepts dangerously_pull_public_prompt flag.
```

## Full Code example 

```py
from langchain_classic.agents import create_react_agent, AgentExecutor
from langchain_community.tools import DuckDuckGoSearchRun
from langsmith import Client    

serch_tool = DuckDuckGoSearchRun()

prompt = Client().pull_prompt(
    "hwchase17/react",
    dangerously_pull_public_prompt=True,
)

# Create the agent
agent = create_react_agent(
    llm=model,
    tools = [serch_tool],
    prompt=prompt,
)

# Create the executor
agent_executor = AgentExecutor(
    agent=agent,
     tools = [serch_tool],
    verbose=True,
    return_intermediate_steps=True
)
result = agent_executor.invoke({
    "input": "What is the capital of India, and what is its population?"
})

print(result["output"])
'''
The capital of India is New Delhi (often referred to simply as Delhi), and its population is over 33 million people.
'''
```

### verbose = True

Displays execution logs while the agent runs.

### return_intermediate_steps = True

Returns the agent's tool actions and observations as part of the result dictionary.	result["intermediate_steps"]

-------------

# hwchase17/react prompt structure

```
Answer the following questions as best you can. You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought:{agent_scratchpad}
```

---------------

# create_agent() -  a modern way

`create_agent()` is LangChain 1.x’s `high-level agent API` to create agents. You pass a model and tools, it runs the tool-calling loop for you (decide → call tool → observe → repeat until a final answer), so you usually don’t need a separate AgentExecutor.

Under the hood, `create_agent()` is built on `LangGraph`. This also gives it access to state management, checkpointing, and middleware for more advanced workflows.

## What problem does `create_agent()` solve?

Without create_agent(), you would need to manage several things yourself:

1. Send the user's query to the LLM.
2. Let the LLM decide whether a tool is required.
3. Identify which tool to call.
4. Execute the selected tool.
5. Send the tool result back to the LLM.
6. Continue until the LLM produces a final answer.

------------


## Code example of create_agent

```py
from langchain.agents import create_agent

# You can pass model, tools and system_prompt here only.
agent = create_agent(
    model=model,
    tools=tools,
    system_prompt="You are a helpful assistant."
)
# It takes messages list to invoke.
result = agent.invoke({
    "messages": [
        {"role": "user", "content": "Check order status for order 2235"}
    ]
})
print(result["messages"][-1].content)

# You can also inspect the entire conversation:
for message in result["messages"]:
    print(type(message).__name__, ":", message.content)
```
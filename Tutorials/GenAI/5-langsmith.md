# Why are LLM-based applications more difficult to test compared to traditional applications?*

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

**Essentially, observability helps us answer one important question:**

> "Why is something happening inside the system, even when we didn't anticipate that problem?"

----------

**LangSmith** `is a unified observability & evaluation platform` where teams can debug, test, and monitor Al app performance.

It helps developers understand what is `happening inside an LLM application` or Agentic AI workflow.

For example, imagine our Trip Booking Agent:    

If the agent selects the wrong tool or gives an incorrect answer, how would we identify where the problem occurred?

**This is the problem LangSmith helps solve.**

## Who developed?

LangSmith was `developed by LangChain`. It is `part of the LangChain ecosystem`, but it can also be used to monitor applications built with other supported frameworks and model providers.

## What problem it solve?

Before LangSmith, developers often `relied on basic application logs`, which were insufficient to understand complex LLM and agent execution.

Its main purpose is to make LLM applications observable and easier to debug, evaluate and improve.

## How it works?

Langsmith works during the execution of your application. Once tracing is enabled, supported LangChain and LangGraph operations are traced automatically.

LangSmith captures these operations as a `Trace`.

**A trace contains multiple Runs**, where each `run` represents an individual operation, such as:

- LLM invocation.
- Agent execution.
- Tool invocation.
- Retriever execution.
- Custom function execution.

And **It trace**- Input & Output, All the intermediate steps, Latency, Token Usage, Cost, Error, Tags, Metadata, Feedback.

You can `open a trace in the LangSmith dashboard` and inspect each step to identify exactly where something went wrong.

## Integration?

**For a Python application, you can enable tracing through environment variables:**

```py
import os

os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_API_KEY"] = "your_api_key"
os.environ["LANGSMITH_PROJECT"] = "Trip-Booking-Agent"
```

After configuring tracing, supported LangChain/LangGraph executions are captured and sent to your LangSmith project.

## LangSmith Trace

Lets see how tracing looks on Dashboard.

```
Trip-Booking-Agent - Completed
Trace ID: abc-123 · Total latency: 2.4 seconds

Hotel Agent - Success
Total execution time: 1.8 seconds

LLM Call - 0.7s
Prompt: Find hotels in Jaipur under ₹5,000.
Output: Select hotel_search tool.

Tool Invocation - 0.1s
Tool: hotel_search
Arguments: city=Jaipur, max_price=5000

External Hotel API - 0.6s
Output: 5 hotels returned.

LLM Response - 0.4s
Output: Three suitable hotel recommendations.
```

**What if the Hotel API fails?**

```
Hotel Agent Trace -         Error
LLM Call -                  Success
Hotel Search Tool -         Success
External Hotel API -        Error - HTTP 503

```

----------




## LangSmith Python package

The LangSmith Python package and the environment variables (os.environ) serve different purposes.

**OS Variables** - This tells your application to send supported traces to LangSmith.

**LangSmith package** -  The package provides Python APIs to interact with LangSmith programmatically.

For example, you can:

- Create and manage datasets.
- Run evaluations.
- Create custom evaluators.
- Log feedback and scores.
- Manage traces programmatically.

----------

## LangSlice Sample application

LangSlice is a fictional pizza restaurant `application created by LangChain` for its LangSmith Essentials learning course.

LangSlice is a sample application for learning how to trace, debug, test and monitor AI agents using LangSmith.

For example, the agent might confirm a pineapple pizza order even though pineapple is out of stock. The trace helps you discover where the failure occurred.

-------------

```
LangSmith can show you which tool was called, but `it does not automatically know whether that was the correct tool` for the user's request. For this we use langsmith evals.
```
--------

# Other Features of LangSmith

## Monitoring and Alerting

`Monitoring` in LangSmith `looks across many traces at once` to track the overall health of your LLM system.
It aggregates `key metrics like latency` (P50, P95, P99), `token usage, cost, error rates`, and success rates. 

You can `set up alerts to notify` you when these metrics drift outside acceptable ranges (e.g., a spike in latency, higher error rates, or unexpected cost growth).

**Why it matters:**

In production, issues often appear first as patterns across multiple runs rather than in a single trace. Monitoring helps you catch these early signals before they impact users at scale. Instead of waiting for customer complaints, you're proactively alerted when performance degrades or costs spike, enabling faster response and more reliable applications.

## LangSmith Evaluation Feature

LangSmith has a `separate Evaluation feature` in addition to tracing.

And it checks whether the execution was correct using evaluators and test datasets.

**In LangSmith, you can create:**

- `Datasets`: Store test inputs and expected outputs.  
- `Evaluators`: Define rules to judge results.  
- `Experiments`: Run your application against the dataset and review scores.

**How do we detect this automatically?**

We need to implement an evaluation mechanism:

1. `Define expected dataset`: hotel-related queries should invoke hotel_search.  
2. Run the agent against the test dataset.
3. Compare the actual tool invocation with the expected tool.
4. Calculate tool-selection accuracy and flag failures.

## Prompt Experimentation Feature

`Prompt Experimentation in LangSmith` allows you to systematically test and compare different prompt versions. 

You can run A/B tests across prompts on the same dataset, track their performance against evaluation metrics, and record the outcomes. Results are stored over time, giving you a clear history of which prompt variations worked best and under what conditions.

## Dataset Creation and Annotation

- Provides tools to build datasets for evaluation and fine-tuning.
- Supports manual annotation (e.g., labeling whether an answer is correct).
- Stores datasets versioned for reuse across projects.

Why it matters:

High-quality datasets are critical for evaluation and feedback loops.

Example:
- Customer support: Build a dataset of common questions + expected answers.
- Use it to benchmark your RAG agent every time you change retrieval logic.
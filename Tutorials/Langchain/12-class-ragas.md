# **RAGAS – Introduction**

Let's understand RAGAS from the basics, keeping your existing RAG application in mind.

You already have:

- Documents converted into embeddings.
- Embeddings stored in **FAISS vector storage**.
- A retriever that fetches relevant document chunks.
- An LLM that generates answers using the retrieved context.

Your RAG application is working. Now the question is: **How do we know whether it is actually giving good and accurate answers?**

That's where RAGAS comes in.

## 1. What is RAGAS?

**RAGAS = Retrieval Augmented Generation Assessment**

`An open-source framework for evaluating RAG applications.` RAGAS helps us measure the quality and performance of a RAG application.

`It evaluates two important things:`

1. **Retrieval quality:** Is your retriever fetching the correct and relevant document chunks?
2. **Generation quality:** Is your LLM generating accurate answers based on the retrieved context?

## 2. Who created RAGAS?

RAGAS was introduced first in a research paper **"RAGAs: Automated Evaluation of Retrieval Augmented Generation"**, that was published in 2024 at the EACL conference by researchers and developers.

## 3. Which problem does RAGAS solve?

Consider an example from your PDF-based RAG application.

User asks:

*"What is the company's leave policy?"*

Your application retrieves 5 document chunks and generates an answer.

But there are possible problems:

| Problem             | What can go wrong?                                     |
| ------------------- | ------------------------------------------------------ |
| Retrieval problem   | FAISS retrieves irrelevant chunks.                     |
| Missing information | Important information is not retrieved.                |
| Hallucination       | LLM generates information not present in the context.  |
| Incorrect answer    | LLM misunderstands the retrieved information.          |
| Irrelevant answer   | LLM gives an answer that doesn't address the question. |

Your application can generate an answer without telling you whether it is correct.

**RAGAS helps identify and measure these problems using evaluation metrics.

-------

# RAGAS – Required Packages & Evaluation Metrics

```bash
pip install ragas
```

| Package            | Purpose                                            |
| ------------------ | -------------------------------------------------- |
| `ragas`            | Evaluate RAG application                           |
| `datasets`         | Prepare evaluation datasets                        |

## **2. Most important RAGAS metrics**

The official RAGAS documentation categorizes metrics into different groups.

`Retrieval Augmented Generation`: Evaluate RAG retrieval and answer
`NVIDIA Metrics`: Evaluate answer accuracy, context relevance and groundedness

There are other metrics group (Agents, SQL, General Purpose etc) but above two are must learn.

### RAG metrics

Faithfulness, Response Relevancy, Context Precision, Context Recall, Context Entities Recall, Noise Sensitivity.

### NVIDIA metrics

Answer Accuracy, Context Relevance, Response Groundedness.

--------

# Faithfulness

Checks whether the LLM is making claims that are supported by the retrieved context.

**How it works?**

RAGAS sends a `prompt to the evaluator LLM` asking it to break the generated answer into smaller, independently verifiable statements. It also send question to help the evaluator understand the context.

**Question**: "What is the company's annual leave allowance?"

**Retrieved context:**

1. Employees receive 20 days of annual paid leave.
2. Employees receive 10 days of sick leave.
3. The company provides health insurance.

**Generated Answer:**

'Employees receive 20 days of annual paid leave. They can also carry forward 5 unused days to the next year'

#### RAGAS will create some claims based on above answers -

**Claim 1**: Employees receive 20 days of annual paid leave.

**Claim 2**: Employees can carry forward 5 unused days to the next year.

#### Why need claims?

Because the first claim might be correct while the second might be incorrect. We need to evaluate them independently.

```
Faithfulness Score = Supported claims / Total claims

In above example - 1 supported claim out of 2.

Score = 0.50 (This means only 50% of the answer's claims are supported by the retrieved context)
```

#### Range 

```
0.90 – 1.00	Excellent Highly faithful
0.80 – 0.89	Very Good
0.70 – 0.79	Good
0.50 – 0.69	Average
Below 0.50 (50%) -  Poor
```

NOTE - `Faithfulness uses an LLM as a Judge` to perform above claim creation and verification.

#### How can we see these claims and prompts?

`statement_generator_prompt` – extracts claims.  
`nli_statement_prompt` – verifies claims against context.

```py
from ragas.metrics.collections import Faithfulness

scorer = Faithfulness(llm=evaluator_llm)

print(scorer.statement_generator_prompt)
print(scorer.nli_statement_prompt)
```

# Answer Relevancy

Checks whether the generated `answer actually addresses the user's question`. It does not primarily check whether the answer is factually correct.

**Generated Answer:**

"The company provides health insurance and 10 days of sick leave."

**Answer Relevancy uses an interesting approach.**

It uses:
- `LLM as Judge`: Generates possible questions from the generated answer.
- `Embedding Model`: Compares those generated questions with the original question using cosine similarity.

**Step 1**: **Generate possible questions from the answer.**

1. How many days of sick leave are provided?
2. What health insurance benefits does the company offer?
3. Does the company provide health insurance?

**Step 2**: Convert the original question and all generated questions into embeddings.

**Step 3 – Cosine Similarity**: Compare each generated question embedding with the original question embedding.

**Step 4 – Final Score**: 

Let's assume the embedding model returns these similarity scores:

```
Generated question	Similarity
Question 1	        0.25
Question 2	        0.30
Question 3	        0.20

Calculation: 0.25 + 0.30 + 0.20  / 3 = 0.25

Answer Relevancy = 0.25
```

This indicates that the generated answer does not address the original question well.

#### Implementation

```py
from ragas.metrics.collections import ResponseRelevancy

scorer = ResponseRelevancy(
    llm=evaluator_llm,
    embeddings=embedding_model
)
```

# Context Precision

Checks whether the retrieved `chunks are relevant to the user's question` and whether relevant chunks appear higher in the results.

Example: FAISS retrieves 5 chunks, but only 2 are relevant.

Context precision will be affected.

# Context Recall

Checks whether the `retrieved context contains all the information needed to answer` the question.

Example: The answer requires information from 3 document sections, but FAISS retrieves only 1.

Context recall will be low.

# Answer Correctness

`Answer Correctness`: Is the answer factually correct compared with the `expected answer` (ground-truth)?

**Ground Truth:**: (We create this dataset during testing)

"Employees receive 20 days of annual paid leave per year."

**Generated Answer:**

"Employees receive 20 days of annual paid leave per year. They can also carry forward 5 unused days."

**The generated answer contains two pieces of information:**

1. Employees receive 20 days of annual paid leave.  
2. Employees can carry forward 5 unused days.

The first statement matches the Ground Truth. The second statement is additional information that is not supported by the Ground Truth.

So, Answer Correctness should be affected.

### How does RAGAS measure Answer Correctness?

RAGAS combines **two evaluation approaches**:

1. **Factual Correctness**: Factual Correctness extracts Claims from Generated Answer and from Ground truth. It uses `LLM as a Judge` and compare both claims and find score
.
2. **Semantic Similarity**: The embedding model measures the semantic similarity between the generated answer and Ground Truth.

`RAGAS combines both evaluations to produce the final score.`

-----

# Installation for your project

Start with:

```
pip install ragas

pip show ragas
```

Official installation guide: [RAGAS Installation](https://docs.ragas.io/en/latest/getstarted/install/?utm_source=chatgpt.com).

# Answer Correctness Evaluation

## Older way - 

**LangchainLLMWrapper and LangchainEmbeddingsWrapper are deprecated now.**

```py
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper

from ragas.metrics.collections import AnswerCorrectness
```

## Modern way - RAGAS's `llm_factory()`

`ragas.metrics.collections.AnswerCorrectness` metric requires a `modern RAGAS InstructorLLM`.

RAGAS provides an `llm_factory() interface`, and `Ollama exposes an OpenAI-compatible API`. We can connect our local ollama model `llama3.1:8b model` through that API.

**What is use of OpenAI here with Ollama?**

RAGAS's llm_factory() `accepts an OpenAI-compatible client`. So we use the OpenAI Python client configured with Ollama's local API URL.

Syntex: llm_factory('your_model', client=openai_client) 

```py
import instructor
from openai import OpenAI
from ragas.llms import llm_factory

# Connect to local Ollama server
client = OpenAI(
    api_key="ollama",
    base_url="http://localhost:11434/v1"
)

# Create modern RAGAS LLM
evaluator_llm = llm_factory(
    "llama3.1:8b",
    client=client,
    mode=instructor.Mode.MD_JSON # MD_JSON - asks the model to return structured JSON
)
```

`api_key="ollama"` is a placeholder; it is not your OpenAI API key.   
`base_url` points to your local Ollama server.  
`llama3.1:8b` performs the actual evaluation.

### Next Important part - create evaluation embedding

RAGAS 0.4.4 Collections API expects a `BaseRagasEmbedding` object, whereas OllamaEmbeddings
is a LangChain embedding object.

```py
from ragas.embeddings import BaseRagasEmbedding

# Create our own Class that inherits from BaseRagasEmbedding.
# OllamaRagasEmbeddings → Adapter that provides the interface RAGAS Collections expects.

class OllamaRagasEmbeddings(BaseRagasEmbedding):

    def __init__(self):
        super().__init__() # Call the constructor of the base class.
        self.model = OllamaEmbeddings(
            model="nomic-embed-text:v1.5" # defined hardcoded model name here, we can take this in args
        )

    def embed_text(self, text, **kwargs):
        return self.model.embed_query(text)

    async def aembed_text(self, text, **kwargs):
        return await self.model.aembed_query(text)

```

Both methods perform the same task: convert text into an embedding vector.

But both are declared as @abstractmethod in BaseRagasEmbedding class so required to be implemented:

1. `embed_text()` – synchronous embedding.
2. `aembed_text()` – asynchronous embedding.

```py
evaluator_embeddings = OllamaRagasEmbeddings()
```

```py
from ragas.metrics.collections import AnswerCorrectness

answer_correctness = AnswerCorrectness(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings
)
result = answer_correctness.score(
    user_input="What is the company's annual leave allowance?",
    response="Employees receive 25 days of annual paid leave.",
    reference="Employees receive 20 days of annual paid leave."
)

print("Answer Correctness:", result)
# Answer Correctness: MetricResult(value=0.7278715266844159)

```
This means RAGAS evaluated your generated answer as having approximately `0.73 Answer Correctness` on a scale of 0 to 1.

The answers are semantically very similar, but the number of leave days is incorrect.

```
Score	    General interpretation
0.90–1.00	Very high
0.75–0.89	Good
0.50–0.74	Moderate
0.00–0.49	Low
```

-------------

# Faithfullness evaluation

```
from ragas.metrics.collections import Faithfulness
```

`Faithfulness` does not require an embedding model. It `only needs an evaluator LLM` to check whether the generated answer is supported by the retrieved context.

```py
faithfulness = Faithfulness(
    llm=evaluator_llm
)

retrieved_contexts = [
    "Employees receive 20 days of annual paid leave per year."
]

result = faithfulness.score(
    user_input="What is the company's annual leave allowance?",
    response="Employees receive 20 days of annual paid leave. And They can also carry forward 5 unused days.",
    retrieved_contexts=retrieved_contexts
)

print("Faithfulness:", result)

# Faithfulness: MetricResult(value=0.5)

```

### We can also use Async method ascore - 

```py

import asyncio
async def main():
    result = await faithfulness.ascore(
        user_input="What is the company's annual leave allowance?",
        response="Employees receive 20 days of annual paid leave. And They can also carry forward 5 unused days.",
        retrieved_contexts=retrieved_contexts
    )
    print("Faithfulness:", result)

asyncio.run(main())
```

---------

# Answer Relevancy Evaluation

Answer Relevancy also called Response Relevancy. Unlike Faithfulness, this metric requires both an evaluator LLM and an embedding model.

We alaready seeen `evaluator_llm` and `evaluator_embeddings` configurations above so use same here - 

```py
from ragas.metrics.collections import AnswerRelevancy

answer_relevancy = AnswerRelevancy(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings
)
result = await answer_relevancy.score(
    user_input="What is the company's annual leave allowance?",
    response=  "The company provides health insurance. and 10 days of sick leave."
)
# Answer Relevancy: MetricResult(value=0.6324883427375997)
```

**Why did you get 0.63?**

This is Moderate relevancy. The generated answer discusses employee benefits, but it does not answer the annual leave question.

--------

# Context Precision Evaluation

Context Precision evaluates whether your retriever returns relevant chunks and, importantly, ranks the most relevant chunks higher than irrelevant chunks.

No embedding model is required. The evaluator LLM judges each retrieved chunk against the reference answer.

```py
from ragas.metrics.collections import ContextPrecisionWithReference

# 1. Initialize Context Precision
context_precision = ContextPrecisionWithReference(
    llm=evaluator_llm
)

question = "What is the company's annual leave policy?"

retrieved_contexts = [
    """
    The company provides health insurance and medical benefits to employees.
    """,

    """
    Employees receive 20 days of annual paid leave.
    """,

    """
    Employees can carry forward up to 5 unused annual leave days.
    """
]

ground_truth = """
Employees receive 20 days of annual paid leave.
They can carry forward up to 5 unused days.
"""

# 3. Calculate Context Precision
result = context_precision.score(
    user_input=question,
    retrieved_contexts=retrieved_contexts,
    reference=ground_truth
)

print("Context Precision:", result.value)
# Context Precision: 0.49999999995
```

0.50

Retrieved 3 chunks.
- Chunk 1: Irrelevant (employee health benefits).
- Chunk 2: Relevant (20 days of annual leave).
- Chunk 3: Relevant (5 days carry-forward).

The first retrieved chunk was irrelevant, so it reduced the precision score.

Interpretation: Your retriever returned relevant information, but it also placed an irrelevant chunk at the top. Improving retrieval ranking could improve this score.

## ContextPrecision vs ContextPrecisionWithReference

We used `ContextPrecisionWithReference` because our evaluation example includes a **Ground Truth (Reference) answer**.

The difference is how RAGAS determines whether a retrieved chunk is relevant.

### 1. ContextPrecision

Evaluates the relevance and ranking of retrieved chunks based on the question, `without requiring a ground-truth answer`.

### 2. ContextPrecisionWithReference

Evaluates retrieved chunks `using the reference answer` to determine whether they contain information relevant to the expected answer.

With `ContextPrecisionWithReference`, RAGAS uses the reference answer to judge the relevance of each retrieved chunk.

### Which one should we use?

For our current learning implementation, `ContextPrecisionWithReference` is a good choice because we already have a ground-truth dataset.

If we don't have ground truth, we can use `ContextPrecision`, which evaluates relevance without a reference.

----------

# Context Recall Evaluation

Did your retriever fetch all the important information needed to answer the question?

Context Recall `requires a Ground Truth answer` because RAGAS uses it to identify which facts should have been retrieved. No embedding model is required.

```py
from ragas.metrics.collections import ContextRecall

context_recall = ContextRecall(
    llm=evaluator_llm
)

question = "What is the company's annual leave policy?"

retrieved_contexts = [
    """
    Employees receive 20 days of annual paid leave.
    They can carry forward up to 5 unused days.
    """
]

ground_truth = """
Employees receive 20 days of annual paid leave.
They can carry forward up to 5 unused days.
Employees must request leave at least 2 weeks in advance.
"""


# 3. Calculate Context Recall
result = context_recall.score(
    user_input=question,
    retrieved_contexts=retrieved_contexts,
    reference=ground_truth
)


print("Context Recall:", result.value)
# Context Recall: 0.6666666666666666
```

0.67

- Ground truth contained 3 important claims.
- Retrieved context supported 2 claims.
- 1 claim was missing: employees must request leave at least 2 weeks in advance.

Interpretation: Your retrieved context covered approximately two-thirds of the information required by the ground truth.

-----------

# How to save scores in Python

**Recommend** - saving all evaluation metrics in `one JSON file (ragas_eval.json)`, rather than creating a separate file for every metric.

## Recommended JSON structure

I suggest storing three things:

1. **Input data:** Question, generated answer, retrieved contexts, Ground Truth.
2. **Individual metric scores:** Faithfulness, Answer Correctness, Answer Relevancy, Context Recall, Context Precision.
3. **Evaluation metadata:** Date, model names, RAGAS version.

Example:

```json
{
    "evaluation_info": {
        "ragas_version": "0.4.4",
        "llm": "llama3.1:8b",
        "embedding_model": "nomic-embed-text:v1.5",
        "evaluated_at": "2026-11-25"
    },

    "results": [
        {
            "question": "What is the company's annual leave policy?",

            "generated_answer": "Employees receive 20 days of annual paid leave.",

            "ground_truth": "Employees receive 20 days of annual paid leave.",

            "retrieved_contexts": [
                "Employees receive 20 days of annual paid leave."
            ],

            "scores": {
                "answer_correctness": 0.92,
                "faithfulness": 1.0,
                "answer_relevancy": 0.95,
                "context_recall": 1.0,
                "context_precision": 1.0
            }
        }
    ]
}
```

## Save Code

We can use Python's built-in `json` module. No additional package is required.

```py
import json
from pathlib import Path

file_path = Path("ragas_eval.json")

evaluation_data = {
    "evaluation_info": {
        "ragas_version": "0.4.4",
        "llm": "llama3.1:8b",
        "embedding_model": "nomic-embed-text:v1.5"
    },
    "results": [
        {
            "question": question,
            "generated_answer": generated_answer,
            "ground_truth": ground_truth,
            "retrieved_contexts": retrieved_contexts,
            "scores": {
                "answer_correctness": answer_correctness_score,
                "faithfulness": faithfulness_score,
                "answer_relevancy": answer_relevancy_score,
                "context_recall": context_recall_score,
                "context_precision": context_precision_score
            }
        }
    ]
}

with open(file_path, "w", encoding="utf-8") as file:
    json.dump(evaluation_data, file, indent=4, ensure_ascii=False)

print("Evaluation results saved successfully!")
```

Here, the variables ending in `_score` should contain the actual `.value` from each metric's result.

-----------

# RAGAS metrics – requirements table

| Requirement              | Answer Relevancy | Answer Correctness | Faithfulness | Context Recall | Context Precision |
| ------------------------ | ---------------- | ------------------ | ------------ | -------------- | ----------------- |
| LLM (Judge)              | Yes              | Yes                | Yes          | Yes            | Yes               |
| Embedding Model          | Yes              | Yes                | No           | No             | No                |
| Question                 | Yes              | Yes                | Yes          | Yes            | Yes               |
| Retrieved Context        | No               | No                 | Yes          | Yes            | Yes               |
| Generated Answer         | Yes              | Yes                | Yes          | No             | No                |
| Ground Truth / Reference | No               | Yes                | No           | Yes            | Yes               |
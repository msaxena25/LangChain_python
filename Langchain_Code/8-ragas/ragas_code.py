from langchain_ollama import OllamaEmbeddings
from ragas.metrics.collections import AnswerCorrectness
import asyncio

'''
Older way - LangchainLLMWrapper and LangchainEmbeddingsWrapper are deprecated now.

from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
'''

from ragas.llms import llm_factory
from openai import OpenAI
import instructor

# Create a score dictionary

evaluation_scores_dict = {
    "answer_correctness": None,
    "faithfulness": None,
    "answer_relevancy": None,
    "context_recall": None,
    "context_precision": None
}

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

generated_answer = "Employees receive 20 days of annual paid leave."

# 1. Configure Ollama LLM
client = OpenAI(
    api_key="ollama",
    base_url="http://localhost:11434/v1"
)

evaluator_llm = llm_factory("llama3.1:8b", client=client, mode=instructor.Mode.MD_JSON)

'''
RAGAS 0.4.4 Collections API expects a BaseRagasEmbedding object, whereas OllamaEmbeddings
is a LangChain embedding object.
'''

from ragas.embeddings import BaseRagasEmbedding

# Create our own Class that inherits from BaseRagasEmbedding.
# OllamaRagasEmbeddings → Adapter that provides the interface RAGAS Collections expects.
class OllamaRagasEmbeddings(BaseRagasEmbedding):

    def __init__(self):
        super().__init__() # Call the constructor of the base class.
        self.model = OllamaEmbeddings(
            model="nomic-embed-text:v1.5" # hardcoded model name here, we can take this in args
        )

    def embed_text(self, text, **kwargs):
        return self.model.embed_query(text)

    async def aembed_text(self, text, **kwargs):
        return await self.model.aembed_query(text)

'''
Both methods perform the same task: convert text into an embedding vector. 
But both are declared as @abstractmethod in BaseRagasEmbedding class so required to be implemented:

1. embed_text() – synchronous embedding.
2. aembed_text() – asynchronous embedding.
'''

evaluator_embeddings = OllamaRagasEmbeddings()


#--------------------------------------------------------------------

# Answer Correctness Evaluation

answer_correctness = AnswerCorrectness(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings
)

'''
This means RAGAS evaluated your generated answer as having approximately `0.73 Answer Correctness` on a scale of 0 to 1.

The answers are semantically very similar, but the number of leave days is incorrect.
'''


#--------------------------------------------------------------------

# Faithfullness evaluation

from ragas.metrics.collections import Faithfulness

'''
Faithfulness does not require an embedding model. 

It only needs an evaluator LLM to check whether the generated answer is supported by the retrieved context
'''

faithfulness = Faithfulness(
    llm=evaluator_llm
)

#------------------------------------------------------------------------

# Answer Relevancy Evaluation

from ragas.metrics.collections import AnswerRelevancy

answer_relevancy = AnswerRelevancy(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings
)

'''
Why did you get 0.63?

The generated answer discusses employee benefits, but it does not answer the annual leave question.
'''

#------------------------------------------------------------------------

# Context Precision Evaluation

from ragas.metrics.collections import ContextPrecisionWithReference

# 1. Initialize Context Precision
context_precision = ContextPrecisionWithReference(
    llm=evaluator_llm
)


'''
0.50

Retrieved 3 chunks.
- Chunk 1: Irrelevant (employee health benefits).
- Chunk 2: Relevant (20 days of annual leave).
- Chunk 3: Relevant (5 days carry-forward).

The first retrieved chunk was irrelevant, so it reduced the precision score.

Interpretation: Your retriever returned relevant information, but it also placed an irrelevant chunk at the top. Improving retrieval ranking could improve this score.

'''
#----------------------------------------------------------------

# Context Recall Evaluation

from ragas.metrics.collections import ContextRecall

context_recall = ContextRecall(
    llm=evaluator_llm
)

'''
0.67

- Ground truth contained 3 important claims.
- Retrieved context supported 2 claims.
- 1 claim was missing: employees must request leave at least 2 weeks in advance.

Interpretation: Your retrieved context covered approximately two-thirds of the information required by the ground truth.
'''

#--------------------------------------------------------------------

# score() is only a wrapper around asyncio.run(ascore()).
# Each call opens an event loop and closes it when the call returns.
# Ollama's async embedding client stays tied to the first loop, so a later
# embedding metric fails with "Event loop is closed".
# Score every metric inside this one loop.

async def main():
    correctness = await answer_correctness.ascore(
        user_input=question,
        response=generated_answer,
        reference=ground_truth
    )
    print("Answer Correctness:", correctness.value)
    evaluation_scores_dict["answer_correctness"] = round(correctness.value, 2)

    faith = await faithfulness.ascore(
        user_input=question,
        response=generated_answer,
        retrieved_contexts=retrieved_contexts
    )
    print("Faithfulness:", faith.value)
    evaluation_scores_dict["faithfulness"] = round(faith.value, 2)

    relevancy = await answer_relevancy.ascore(
        user_input=question,
        response=generated_answer
    )
    print("Answer Relevancy:", relevancy.value)
    evaluation_scores_dict["answer_relevancy"] = round(relevancy.value, 2)

    precision = await context_precision.ascore(
        user_input=question,
        retrieved_contexts=retrieved_contexts,
        reference=ground_truth
    )
    print("Context Precision:", precision.value)
    evaluation_scores_dict["context_precision"] = round(precision.value, 2)

    recall = await context_recall.ascore(
        user_input=question,
        retrieved_contexts=retrieved_contexts,
        reference=ground_truth
    )
    print("Context Recall:", recall.value)
    evaluation_scores_dict["context_recall"] = round(recall.value, 2)

asyncio.run(main())

'''
Answer Correctness: 0.738170139096515
Faithfulness: 1.0
Answer Relevancy: 0.7541012520278633
Context Precision: 0.49999999995
Context Recall: 1.0
Evaluation results saved successfully!
'''

#--------------------------------------------------------------------

# Now save the scores to a JSON file

import json
from pathlib import Path

file_path = Path("Langchain_Code/8-ragas/ragas_eval.json")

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
            "scores": evaluation_scores_dict
        }
    ]
}

with open(file_path, "w", encoding="utf-8") as file:
    json.dump(evaluation_data, file, indent=4, ensure_ascii=False)

print("Evaluation results saved successfully!")








# Observations

"""
ERROR: ValueError: Collections metrics only support modern InstructorLLM.
Found: LangchainLLMWrapper. Use: llm_factory('gpt-4o-mini', client=openai_client)

Solution:

ragas.metrics.collections.AnswerCorrectness metric requires a modern RAGAS InstructorLLM. 
So We need to use llm_factory(), which is the newer approach.
"""
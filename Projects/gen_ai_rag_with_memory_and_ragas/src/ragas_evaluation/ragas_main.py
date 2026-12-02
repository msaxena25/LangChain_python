from ragas.metrics.collections import AnswerRelevancy, Faithfulness, ContextPrecisionWithReference, ContextRecall
from ragas.llms import llm_factory
from src.ragas_evaluation.ollama_ragas_embeddings import OllamaRagasEmbeddings
import instructor

from openai import OpenAI
from src.rag.constant import BASE_URL, QUERY_MODEL, EMBEDDING_MODEL
from pathlib import Path
import json

# We will judge our application on below 4 metrics
evaluation_scores_dict = {
    "answer_relevancy": None,
    "faithfulness": None,
    "context_recall": None,
    "context_precision": None
}

# 1. Configure Ollama LLM
client = OpenAI(
    api_key="ollama",
    base_url=BASE_URL
)

# Create evaluator LLM
evaluator_llm = llm_factory(QUERY_MODEL, client=client, mode=instructor.Mode.MD_JSON)

# Create evaluator embeddings
evaluator_embeddings = OllamaRagasEmbeddings()

faithfulness = Faithfulness(
    llm=evaluator_llm
)  

answer_relevancy = AnswerRelevancy(
    llm=evaluator_llm,
    embeddings=evaluator_embeddings
)

context_precision = ContextPrecisionWithReference(
    llm=evaluator_llm
)
context_recall = ContextRecall(
    llm=evaluator_llm
)


async def metrics_evaluation(question, generated_answer, retrieved_contexts, ground_truth):
    try:
        print("Start RAGAS Evaluation...")

        faith = await faithfulness.ascore(
            user_input=question,
            response=generated_answer,
            retrieved_contexts=retrieved_contexts,
        )
        evaluation_scores_dict["faithfulness"] = round(faith.value, 2)

        relevancy = await answer_relevancy.ascore(
            user_input=question,
            response=generated_answer,
        )
        evaluation_scores_dict["answer_relevancy"] = round(relevancy.value, 2)

        precision = await context_precision.ascore(
            user_input=question,
            retrieved_contexts=retrieved_contexts,
            reference=ground_truth
        )
        evaluation_scores_dict["context_precision"] = round(precision.value, 2)

        recall = await context_recall.ascore(
            user_input=question,
            retrieved_contexts=retrieved_contexts,
            reference=ground_truth,
        )
        evaluation_scores_dict["context_recall"] = round(recall.value, 2)

        print("RAGAS evaluation completed")
        save_evaluation_results(question, generated_answer, retrieved_contexts, ground_truth)
        return "RAGAS evaluation completed and saved successfully."

    except Exception as e:
        return f"RAGAS evaluation failed: {e}"

# save this score

def save_evaluation_results(question, generated_answer, retrieved_contexts, ground_truth):
    file = Path("src/ragas_evaluation/ragas_eval_score.json")

    # Create full object for evaluation
    evaluation_info = {
            "ragas_version": "0.4.4",
            "llm": QUERY_MODEL,
            "embedding_model": EMBEDDING_MODEL,
            "results": {
                "question": question,
                "generated_answer": generated_answer,
                "retrieved_contexts": retrieved_contexts,
                "ground_truth": ground_truth,
                "scores": evaluation_scores_dict,
            }
        }

    with open(file, 'w', encoding='utf-8') as file:
        json.dump(evaluation_info, file, ensure_ascii=False, indent=4)

    print("Score saved in file: ", file)

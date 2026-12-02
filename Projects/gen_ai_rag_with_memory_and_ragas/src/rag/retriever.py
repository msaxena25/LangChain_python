from langchain_community.vectorstores import FAISS
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from src.rag.constant import VECTOR_STORE_PATH, EMBEDDING_MODEL, QUERY_MODEL
from src.rag.conversation_memory import ConversationMemory

from src.ragas_evaluation.ragas_main import metrics_evaluation
from src.ragas_evaluation.dataset import evaluation_dataset
import asyncio
memory = ConversationMemory('src/rag/memory.json')

embedding_model = OllamaEmbeddings(
    model=EMBEDDING_MODEL
)

vector_store = FAISS.load_local(
    VECTOR_STORE_PATH, 
    embedding_model, 
    allow_dangerous_deserialization=True,
)

print("FAISS vector store loaded successfully!")

# 3. Create retriever

"""
retriever = vector_store.as_retriever(
   search_type="similarity",
    search_kwargs={"k": 5}
)
"""
retriever = vector_store.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 5, # Number of final documents returned
        "fetch_k": 10, # Number of candidate documents considered before MMR selection
        "lambda_mult": 0.5 # 0.0, 0.5, 1.0 - Balances relevance and diversity
    }
)


parser = StrOutputParser()

llm = ChatOllama(model=QUERY_MODEL, temperature=0.3, num_predict=1024)

"""
prompt = ChatPromptTemplate.from_messages([
    ('system', '''You are a helpful assistant.
     Answer the user's questions using the provided document context and conversation history.
     Context: {context}
     If the answer is not available in the document context, clearly mention that - I dont have answer.
     '''),
     MessagesPlaceholder(variable_name='history'),
     ('human', '{question}')
])
"""

prompt = ChatPromptTemplate.from_messages([
    ('system', """
    You are a helpful assistant. Answer the user's questions using the provided document context.

    Follow these rules:
    1. Use only the information available in the document context.
    2. Do not make assumptions or add information from your own knowledge.
    3. Provide detailed answers with sufficient explanation.
    4. Include relevant points and examples wherever available in the context.
    5. Do not unnecessarily shorten your answers.
    6. If the answer is unavailable, say: "I don't have enough information in the provided documents."
    7. Use conversation history only to understand follow-up questions.
    8. Keep answers clear, accurate, and concise.

    Document Context:
    {context}
    """),
    MessagesPlaceholder(variable_name='history'),
    ('human', '{question}')
])


# Form a Chain
chain = prompt | llm | parser

def get_contexts(question):
    docs = retriever.invoke(question)
    context = "\n".join([doc.page_content for doc in docs])
    return context

def get_ground_truth(question):
    ground_truth = next(
        (item["ground_truth"] for item in evaluation_dataset if item["question"] == question),
        None,
    )
    if ground_truth is None:
        raise ValueError(f"Ground truth not found for question: {question}")
    return ground_truth

async def main():
    while True:
        question = input('Enter your question: ')
        if question == 'exit':
            break
        contexts = get_contexts(question)
        result = chain.invoke({
            'context': contexts,
            "history": memory.get_history(),
            "question": question
        })
        print('-------------------------------')
        print('result', result)
        memory.add_interactions(question, result) # Add interaction to memory
        # Evaluate the result using RAGAS metrics
        ground_truth = get_ground_truth(question)
        eval_message = await metrics_evaluation(
            question, result, contexts, ground_truth
        )
        print('eval_message', eval_message)

asyncio.run(main())

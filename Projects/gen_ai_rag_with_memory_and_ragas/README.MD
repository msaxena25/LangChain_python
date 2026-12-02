# GenAI Assignment: RAG over Research Papers

A local retrieval-augmented generation (RAG) system that answers questions from five NLP research papers, keeps a short conversation history, and scores each answer with RAGAS.

Everything runs on this machine through Ollama. No external embedding or chat API is used.

## What this assignment delivers

- A document index built from the five PDFs in `docs/`.
- A FAISS vector store of those chunks (`faiss_index/`).
- An interactive retriever that answers from retrieved context and recent chat history.
- A fixed evaluation dataset of 10 questions with ground-truth answers.
- A RAGAS evaluation that scores the generated answer and writes the result to `src/ragas_evaluation/ragas_eval_score.json`.

Entry points:

| Step | Command | Module |
|---|---|---|
| Build the index | `python src/rag/document_indexing.py` | `src/rag/document_indexing.py` |
| Ask questions and evaluate | `python -m src.rag.retriever` | `src/rag/retriever.py` |

`src/main.py` is not part of this pipeline.

## Source documents

Five PDFs live in `docs/`. Each file is one paper.

| File | Paper |
|---|---|
| `1706.03762v7.pdf` | Attention Is All You Need (Transformer) |
| `1810.04805v2.pdf` | BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding |
| `1907.11692v1.pdf` | RoBERTa: A Robustly Optimized BERT Pretraining Approach |
| `1910.10683v4.pdf` | Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer (T5) |
| `2005.14165v4.pdf` | Language Models are Few-Shot Learners (GPT-3) |

The evaluation questions cover the Transformer, BERT, RoBERTa, and T5 papers. GPT-3 is still indexed and can appear in retrieved context.

## High-level architecture

Two paths share the same embedding model and the same FAISS index.

**Indexing** runs once. Each PDF is loaded page by page, split into overlapping chunks, embedded, and written into the local FAISS index.

**Query** runs for every question. The question is embedded, MMR retrieval returns five chunks, those chunks plus the last few turns of chat are sent to the answer model, and RAGAS scores the result against the ground truth for that question.

## Tech stack

| Package | Use in this project |
|---|---|
| `langchain` | Orchestrates the RAG chain: prompt, chat model, and string output parser. |
| `langchain-core` | Provides `ChatPromptTemplate`, `MessagesPlaceholder`, `StrOutputParser`, and the human/AI message types used for history. |
| `langchain-community` | Provides `PyPDFLoader`, `RapidOCRBlobParser`, and the LangChain `FAISS` vector-store wrapper. |
| `langchain-ollama` | Connects LangChain to local Ollama models for embeddings (`OllamaEmbeddings`) and answers (`ChatOllama`). |
| `langchain-text-splitters` | Splits each loaded page into overlapping text chunks with `RecursiveCharacterTextSplitter`. |
| `pypdf` | Reads the PDF bytes behind `PyPDFLoader`. |
| FAISS | Similarity-search index that stores chunk embeddings and returns the nearest chunks for a question. |
| `faiss-cpu` | CPU build of the FAISS library. This is the package that actually runs the index on this machine. |
| `ragas` | Scores the RAG output. The metrics used are answer relevancy, faithfulness, context precision, and context recall. |
| `instructor` | Puts the judge model into structured JSON mode so RAGAS can read a numeric score from the Ollama response. |
| `openai` | OpenAI-compatible client pointed at the local Ollama server (`http://localhost:11434/v1`). RAGAS uses this client as the judge LLM. |
| `rapidocr-onnxruntime` | OCR engine used by `RapidOCRBlobParser` to read text inside figures and images in the PDFs. |

## Models and configuration

All tunable values are in `src/rag/constant.py`, except the generation settings, which are set where `ChatOllama` is created.

| Setting | Value | Where |
|---|---|---|
| Embedding model | `nomic-embed-text:v1.5` | Indexing, retrieval, and RAGAS embeddings |
| Answer model | `llama3.1:8b` | `ChatOllama` in the retriever |
| Judge model | `llama3.1:8b` | Same model, called by RAGAS through the Ollama OpenAI-compatible API |
| Ollama base URL | `http://localhost:11434/v1` | RAGAS judge client |
| Chunk size | `1000` characters | `RecursiveCharacterTextSplitter` |
| Chunk overlap | `200` characters | `RecursiveCharacterTextSplitter` |
| Vector store path | `faiss_index` | Saved after every PDF is added |
| Retrieval | MMR, `k=5`, `fetch_k=10`, `lambda_mult=0.5` | Retriever |
| Generation | `temperature=0.3`, `num_predict=1024` | `ChatOllama` |
| Conversation window | last 4 turns (8 messages) | `ConversationMemory` |

The same embedding model is used to build the index and to embed the question. Mixing two embedding models would make similarity search meaningless.

## Approach

The system is a classic RAG pipeline, kept local and small enough to run on one machine.

1. Treat each research paper as the only source of truth for an answer.
2. Load PDFs page by page, including text recovered from images, so figures are not dropped.
3. Chunk with overlap so a sentence cut at a boundary still appears in the next chunk.
4. Embed and store one PDF at a time. Loading all five papers, then embedding them together, was too slow.
5. Retrieve with Maximal Marginal Relevance (MMR) so the five chunks are relevant and not near-duplicates of each other.
6. Instruct the answer model to use only the retrieved context, and to use chat history only to resolve follow-up questions.
7. Score every answer with RAGAS against a hand-written ground truth.

## Implementation

### 1. Document indexing

`src/rag/document_indexing.py` reads every `*.pdf` in `docs/`. If the folder is empty, it stops.

Each PDF goes through three functions, then the index is saved before the next PDF starts:

1. `load_document`
2. `create_chunks`
3. `embed_and_store`

#### Loader

`PyPDFLoader` loads one PDF at a time with:

- `mode="page"` — one LangChain document per page, so page metadata stays attached to the text.
- `extract_images=True` — images on the page are extracted, not skipped.
- `images_parser=RapidOCRBlobParser()` — OCR turns text inside those images into extra page text.

Loading all five PDFs at once with a directory loader did work, and chunking worked too. Embedding that whole batch in one shot took too long, so the script processes one file, stores its vectors, and moves on.

#### Chunking

`RecursiveCharacterTextSplitter` splits the page documents with:

- `chunk_size = 1000`
- `chunk_overlap = 200`

The splitter tries to break on paragraphs, then lines, then spaces, and only then on characters. Overlap of 200 characters keeps context that would otherwise sit on the cut between two chunks.

#### Vector storage

`OllamaEmbeddings` embeds each chunk with `nomic-embed-text:v1.5`.

`FAISS` holds those vectors:

- The first PDF creates the index with `FAISS.from_documents`.
- Every later PDF is added with `add_documents`.
- After each PDF, `save_local("faiss_index")` writes `index.faiss` and `index.pkl`.

Saving after every paper means a long run can be resumed from the files already written, and a crash does not throw away every paper embedded so far.

### 2. Retriever

`src/rag/retriever.py` loads the saved index with the same embedding model. `allow_dangerous_deserialization=True` is required because FAISS stores the index pickle locally and LangChain refuses to load it otherwise.

Search uses MMR, not plain similarity:

| Argument | Value | Meaning |
|---|---|---|
| `k` | 5 | Chunks returned to the prompt |
| `fetch_k` | 10 | Candidates considered before diversity selection |
| `lambda_mult` | 0.5 | Balance of relevance and diversity. `1.0` is pure relevance, `0.0` is pure diversity |

`get_contexts` calls `retriever.invoke(question)` and joins the five `page_content` strings into one context block.

A plain similarity retriever (`search_type="similarity"`, `k=5`) is left in the file as a comment. MMR is the one that runs.

### 3. Answer generation

The chain is `prompt | llm | parser`.

- The prompt is a `ChatPromptTemplate` with a system message, a `MessagesPlaceholder` named `history`, and the human question.
- The system message tells the model to answer only from the document context, to avoid outside knowledge, to give a full explanation when the context supports it, and to say `I don't have enough information in the provided documents.` when it does not.
- History is only for understanding follow-ups, not as a second knowledge source.
- `ChatOllama` runs `llama3.1:8b` at temperature `0.3` with a generation cap of 1024 tokens.
- `StrOutputParser` returns the model text as a string.

### 4. Conversation memory

`src/rag/conversation_memory.py` stores the chat in `src/rag/memory.json`.

- On startup it loads that file into LangChain `HumanMessage` and `AIMessage` objects.
- Each new question and answer is appended, then the list is trimmed to the last 4 turns (8 messages).
- The trimmed list is written back to JSON as `{ "role": "human" | "ai", "content": "..." }`.
- The retriever passes `memory.get_history()` into the prompt on every question.

### 5. Evaluation dataset

`src/ragas_evaluation/dataset.py` holds 10 question and ground-truth pairs. The retriever looks up ground truth by an exact match on the question string, so the typed question has to match the dataset text.

| # | Question topic | Paper |
|---|---|---|
| 1 | Main idea of the Transformer | Attention Is All You Need |
| 2 | Training data and Adam optimizer setup | Attention Is All You Need |
| 3 | Attention definition and the types described | Attention Is All You Need |
| 4 | What BERT stands for, and pre-training vs fine-tuning | BERT |
| 5 | BERT pre-training architecture (`L`, `H`, `A`) | BERT |
| 6 | RoBERTa training changes over BERT | RoBERTa |
| 7 | Character-level BPE vs byte-level BPE | RoBERTa |
| 8 | T5 text-to-text framework and the four example tasks | T5 |
| 9 | Adapter layers and gradual unfreezing | T5 |
| 10 | Five character manipulation tasks | T5 |

### 6. RAGAS evaluation

`src/ragas_evaluation/ragas_main.py` judges each answer with four metrics from RAGAS `0.4.4`:

| Metric | What it checks |
|---|---|
| Answer relevancy | Whether the answer addresses the question that was asked. Uses the judge LLM and embeddings. |
| Faithfulness | Whether the answer stays inside the retrieved context and does not add unsupported claims. |
| Context precision | Whether the retrieved chunks that matter are ranked ahead of chunks that do not. Needs the ground truth. |
| Context recall | Whether the retrieved chunks cover the facts present in the ground truth. |

The judge LLM is `llama3.1:8b` through `llm_factory`, with `instructor.Mode.MD_JSON`, on an OpenAI client whose `base_url` is the local Ollama server. The API key is the placeholder string `ollama`.

Answer relevancy also needs embeddings. RAGAS does not call Ollama embeddings directly, so `OllamaRagasEmbeddings` in `ollama_ragas_embeddings.py` wraps `OllamaEmbeddings` and implements `embed_text` / `aembed_text` on top of `BaseRagasEmbedding`. It uses the same `nomic-embed-text:v1.5` model as the index.

`metrics_evaluation` is async. The retriever runs it with `asyncio.run` after each answer, then `save_evaluation_results` overwrites `src/ragas_evaluation/ragas_eval_score.json` with the question, generated answer, retrieved context, ground truth, and the four scores.

While testing, the metrics are turned on one at a time so a single score can be checked before the next one is trusted. In the current file only answer relevancy is uncommented. For submission, faithfulness, context precision, and context recall are uncommented and all four scores are written.

## How to run

1. Install [Ollama](https://ollama.com/) and pull both models:

   ```bash
   ollama pull nomic-embed-text:v1.5
   ollama pull llama3.1:8b
   ```

2. Create a virtual environment and install dependencies:

   ```bash
   pip install -r requirements.txt
   pip install faiss-cpu ragas instructor openai rapidocr-onnxruntime
   ```

3. From the project root, build the index. This calls Ollama once per chunk and takes a while.

   ```bash
   python src/rag/document_indexing.py
   ```

4. Start the question loop:

   ```bash
   python -m src.rag.retriever
   ```

5. Type a question that matches `evaluation_dataset` exactly. Type `exit` to stop.

The retriever raises `Ground truth not found for question` when the typed text is not one of the 10 dataset questions, because evaluation always looks up a reference answer.

## Sample evaluation result

`ragas_eval_score.json` currently stores one test run, with only answer relevancy enabled:

| Field | Value |
|---|---|
| Question | What is the main idea proposed in article Attention Is All You Need? |
| Judge / answer model | `llama3.1:8b` |
| Embedding model | `nomic-embed-text:v1.5` |
| Answer relevancy | `0.95` |
| Faithfulness, context precision, context recall | not scored in this run |

The generated answer correctly names the Transformer as an attention-only architecture that replaces recurrent and convolutional sequence models. The retrieved context for that run also contains passages from other papers, which is why context precision and context recall are part of the final scoring.

## Project structure

```text
GenAI_Assignment/
├── docs/                          # five research-paper PDFs
├── faiss_index/                   # index.faiss and index.pkl
├── requirements.txt
├── src/
│   ├── main.py                    # unused placeholder
│   ├── rag/
│   │   ├── constant.py            # models, chunk size, paths
│   │   ├── document_indexing.py   # load, chunk, embed, save
│   │   ├── retriever.py           # MMR retrieval, answer loop, RAGAS call
│   │   ├── conversation_memory.py # last 4 turns, persisted to JSON
│   │   └── memory.json
│   └── ragas_evaluation/
│       ├── dataset.py             # 10 questions and ground truths
│       ├── ollama_ragas_embeddings.py
│       ├── ragas_main.py          # four RAGAS metrics
│       └── ragas_eval_score.json  # latest scores
```

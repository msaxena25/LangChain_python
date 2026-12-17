# Vector Store Vs Vector Database

## Vector Store

o Typically refers to a `lightweight library` or service that focuses on storing vectors (embeddings) and performing similarity search.

o May not include many traditional database features like transactions, rich query languages, or role-based access control.

o Ideal for prototyping, smaller-scale applications

o Examples - `FAISS`, `Chroma`, `PineconeVectorStore` 

## Vector Database

o A full-fledged database system designed to store and query vectors where you can do SQL operations.

Pinecone, ChromaDB

**Important: Vector database is effectively a vector store with extra database feature.**

For example, when you use LangChain's Chroma integration, it provides the vector store interface, while ChromaDB provides the underlying vector storage and search functionality.

------

# How we effeciently find smiliar Embeddings from Vector Store

**Indexing** is the process of organizing vectors so that we can efficiently find similar vectors without necessarily comparing the query against every stored vector.

There are two common approaches.

**Approach A: Exact Search (Brute Force)**

The database calculates the distance between the query vector and every stored vector.

**Approach B: Approximate Nearest Neighbor (ANN)**

For large datasets, vector databases commonly `use indexing techniques such as HNSW or IVF`.

Instead of exhaustively comparing the query against every vector, the index helps navigate toward promising nearby vectors.

For example, `HNSW (Hierarchical Navigable Small World)` uses a hierarchical graph structure to efficiently explore neighboring vectors.

**we don't manually configure HNSW or other indexing algorithms in everyday LangChain projects.** They are often handled automatically by the vector database.

--------

# ChromaDB

Chroma DB is a Vector database that provides some feature of database as well.
Chroma - Vector store Interface

## Required packages 

```py
pip install -U langchain-chroma
pip install -U chromadb

# We dont need to import chromadb packaage in code. langchain-chroma use that internally.
```

## Create vector store from Chroma Class

```py
from langchain_core.documents import Document
from langchain_chroma import Chroma

embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=os.getenv("GOOGLE_API_KEY")
    )

# lets create vector_store 
vector_store = Chroma(
    collection_name="learning_notes",
    persist_directory="./chromadb", # foldername where chromedb will store.
    embedding_function=embedding_model
)
```

Chroma creates a directory named `chroma_db` in your current working directory. It manages its own internal database and index files there.

## Adding documents

```py
documents = [
    Document(
        page_content="Python is a programming language used for AI and machine learning.",
        metadata={"topic": "Python", "source": "notes_1"},
        id="doc_1" # optional but recommended to add id to the documents while adding them to the vector store.
    )
]
vector_store.add_documents(documents=documents)
```

## Chroma.from_documents()

`Chroma.from_documents() `is a class method that creates a Chroma vector store and adds the provided documents to it. You dont need to call add document method seperately.

```py
from langchain_chroma import Chroma

vector_store = Chroma.from_documents(
    documents=documents,
    embedding=embeddings,
    collection_name="learning_notes",
    persist_directory="./chroma_db"
)
```

## Get documents

```py
# return all documents dictionary
documents = vector_store.get() 

# Get document By id or ids
doc_ids: dict[str, Any] = vector_store.get(ids=['doc_1'])["ids"]
print('doc_ids', doc_ids)

#view documents with metadata using include prop
documents = vector_store.get(include=["documents", "metadatas"])

```

## similarity_search

```py
# k is the number of related documents to return
documents = vector_store.similarity_search(query="What is Python?", k=2)

# similarity_search with score
documents = vector_store.similarity_search_with_score(query="What is Python?", k=1)

# filter options - topic, source, id (associated metadata values)
documents = vector_store.similarity_search(
    query="", k=1, filter={"topic": "LangChain"})
```

## Update and delete document

```py
document= Document(page_content="Python is a programming language used for AI and machine learning.", 
metadata={"topic": "Python", "source": "notes_1"}, id="doc_1")

# update single doc
vector_store.update_document(document_id="doc_1", document=document)

# update multiple or single doc
vector_store.update_documents(ids=["doc_1"], documents=[document])

# delete documents from the vector store
vector_store.delete(ids=["doc_1"])
```

## Checking Existing document

```py

# First extract Ids from documents list
document_ids: list[str | None] =  [doc.id for doc in documents]
print('document_ids', document_ids)

# Now check if the embeddings already exist in the vector store
embeddings_ids: dict[str, Any] = vector_store.get(ids=document_ids)["ids"]
print('embeddings_ids', embeddings_ids)
# embeddings_ids ['doc_1', 'doc_2', 'doc_3', 'doc_4']

# Now find the new ids which need to be added to the vector store

new_docs = [doc for doc in document_ids if doc.id not in embeddings_ids]
print('new_docs', new_docs)
# new_ids []

if new_docs:
    new_added_docs_ids = vector_store.add_documents(documents=new_docs)
    print('New documents added to the vector store', new_added_docs_ids)
else:
    print('All documents already exist in the vector store')
```

-------


# FAISS Vector store

The main difference b/w FAISS & Chroma is that `FAISS is primarily a vector-search library`, while `Chroma provides a database with named collections`.

FAISS creates an `in-memory vector index` and associates it with the document store. You don't need a collection name because this index object itself represents your current set of vectors and documents.

## Required package

**langchain-community** - Provides the integration that lets you use FAISS through a familiar LangChain interface.

**faiss-cpu** - The Python-installable package that provides FAISS functionality using your CPU.

```
pip install -U langchain-community
pip install -U faiss-cpu
```

## Create store

```py
# Without save_local() - Default storage -  In memory

vector_store = FAISS.from_documents(
    documents=documents,
    embedding=embeddings
)

# With save_local()

vector_store = FAISS.from_documents(documents, embeddings)
vector_store.save_local("my_faiss_index") # directory name
```

**Compare the two:**

| Feature                   | FAISS                           | Chroma                                                  |
| ------------------------- | ------------------------------- | ------------------------------------------------------- |
| Collection name required? | No                              | When using named collections, yes                       |
| Default storage           | In memory                       | Persistent or in memory, depending on configuration     |
| Multiple collections      | Create separate indexes/objects | Create named collections                                |
| Save data to disk         | Explicitly save the index       | Can persist automatically with persistent configuration |
| Search                    | Vector similarity search        | Vector similarity search                                |

## How does FAISS store your documents?

1. The embedding model converts each document into a numerical vector.
2. FAISS adds those vectors to its search `index`.
3. LangChain maintains a mapping between index entries and the original Document objects, including their metadata.
4. IF you skip directory name (means skip `save_local()`) - `index remains in memory (RAM)`. It is not automatically saved to a directory.
5. If you provide a directory name, `FAISS saves the index files inside the [directory_name]` relative to your current working directory.
    - This saves the FAISS index and its associated document data to disk.
    - Next time, instead of recreating the index from the documents, load the saved index.
    - The original documents do not need to be embedded again when you load the saved index.
6. Load saved index & retrieve document.


## Load data from FAISS - FAISS.load_local()

```py

# load
loaded_vector_store = FAISS.load_local(
    "my_faiss_index", # index name.
    embeddings,
    allow_dangerous_deserialization=True # required
)
```

**Security note:** Only load a saved FAISS store using `allow_dangerous_deserialization=True` when you trust the files. The saved document store can use Python pickle deserialization, which can execute malicious code.

## 4. How would you separate Notes and Books in FAISS?

You could create two independent indexes:

```py
# pass notes documents - it will crete notes Index 
notes_store = FAISS.from_documents(
    documents=notes_documents,
    embedding=embeddings
)

# pass books documents - it will create seperate books index
books_store = FAISS.from_documents(
    documents=books_documents,
    embedding=embeddings
)
```

Now `notes_store` searches Notes, and `books_store` searches Books.

**Remember:** In Chroma, you can organize data into named collections within a database. In FAISS, you typically manage separate index objects and decide how and where to save them.

--------

## General Question -  Is there any use of temperature in Embedding?

No. Temperature is generally not applicable to embedding models, whether you are generating embeddings for documents or user queries.

Temperature is a parameter used with generative LLMs to control randomness in their responses.

Embedding models work differently. They convert text into numerical vectors based on learned representations.

-----------

# Retriever

`Retriever is a component in LangChain` that fetches relevant document from a data source in response to a user query.

Most important part is all `retrievers in LangChain are Runnables`. Means they all have **invoke** method.

## Types of Retriever

Generally Retrievers are classified in two types.

1. `Data source based Retriever`: Wikipedia retriever, Vector store retriever, Archieve retriever

2. `Search strategy based retriever`: MMR, Multi query Retriever, Contextual compression

## Wikipedia Retriever

WikipediaRetriever is a retriever that fetches information from Wikipedia. LangChain's implementation uses a Wikipedia API wrapper to search Wikipedia and return the results as LangChain Document objects.

**Package required:** langchain_community and `Wikipedia`

```py
from langchain_community.retrievers import WikipediaRetriever

retriever = WikipediaRetriever(
    lang="en",
    top_k_results=3,
    doc_content_chars_max=4000
)

# this is runnable thats why we have invoke method.
docs = retriever.invoke("History of India")

for i, doc in enumerate(docs, start=1):
    print(f"\nDocument {i}")
    print("Metadata:", doc.metadata)
    print("Content:", doc.page_content[:500])
```

------

## Vector store Retriever

A Vector Store Retriever in LangChain is the most common type of retriever that lets you search and fetch documents from a vector store based on semantic similarity using vector embeddings.

## Create retriever

```py
retriever = vector_store.as_retriever(
    search_kwargs={"k": 3}
)

# as_retriever() converts your vector store into a retriever.
# k: 3 means retrieve the 3 most relevant documents for a query.
```

## Use the built-in similarity search

This will also give same result as retriever.

```py
results = vector_store.similarity_search( # Search strategy: Similarity, MMR, or score-threshold search
    "What is Python?",
    k=2
)

for doc in results:
    print(doc.page_content)
```

## Code example

```py

books_documents: list[Document] = [
    Document(
        page_content="Ramayan is a book written by Valmiki. This is the story of Ram and his wife Sita. This is a very famous book in India.", 
        metadata={"topic": "Ramayan", "source": "notes_1"}, 
        id="doc_5"
        )
    ]

vector_store = Chroma.from_documents(
    documents=books_documents,
    collection_name="books",
    persist_directory="./chromadb", # foldername where chromedb will store.
    embedding=embedding_model
)

retriever = vector_store.as_retriever(
    search_type="similarity", # mmr, similarity_score_threshold
    search_kwargs={"k": 1}
)

result = retriever.invoke("Who wrote the book Ramayan?")
print('result', result[0].page_content)
# Ramayan is a book written by Valmiki. This is the story of Ram and his wife Sita. This is a very famous book in India.

result = retriever.invoke("Who wrote the book Mahabharat?")
print('result', result[0].page_content)
# Ramayan is a book written by Valmiki.
```

1. I asked query on Mahabharat.
2. It searches in document but not found exact anything on this query.
3. Then it finds closest document and returns.

By default, a similarity-based retriever find the most similar documents. It does not automatically verify that a document contains the answer to your question.

**The key distinction:** finding the closest document is not the same as finding a relevant document.

## Solution with similarity score threshold

```py

retriever = vector_store.as_retriever(
    search_type="similarity_score_threshold",
    search_kwargs={"k": 1, "score_threshold": 0.8}
)
result = retriever.invoke("Who wrote the book Mahabharat?")
print('result with similarity score threshold', result[0].page_content)
# Now get Error - No relevant docs were retrieved using the relevance score threshold 0.8

```

## score_threshold range 0 to 1
```
Threshold	    Behavior

0.3	            Less strict — more documents may pass
0.5	            Moderately strict
0.8	            Strict — only higher-scoring documents pass
0.95	        Very strict — fewer documents may pass
```

-------

## LangChain: MMR Retriever

MMR stands for `Maximum Marginal Relevance`. It is a retrieval strategy that tries to return documents that are both `relevant to your query and diverse from one another`.

**Problem**: similarity-based retriever can find documents but may be they contain `overlapping` information. 

This problem MMR tries to solve: redundant results.

## 2. How does MMR work?

MMR considers two things when selecting documents:

1. `Relevance`: How similar is the document to the user's query?
2. `Diversity`: How different is the document from doc that are already selected?

## MMR Code

```py

retriever = vector_store.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 3, # Number of final documents returned
        "fetch_k": 10, # Number of candidate documents considered before MMR selection
        "lambda_mult": 0.5 # 0.0, 0.5, 1.0 - Balances relevance and diversity
    }
)
```
------------    


# Multi query Retriever

Sometimes a single query might not capture all the ways information is phrased in your documents.

For example:

**Query:** "How can I stay healthy?" (this is very broad query and could have multiple queries.)

Could mean:

. What should I eat?
. How often should I exercise?
. How can I manage stress?

MultiQuery Retriever uses an `LLM to generate multiple alternative queries`, searches with those queries, and combines the retrieved documents.


## Package required -

langchain_classic

```py
# below is new way to import MultiQuery Retriever
from langchain_classic.retrievers import MultiQueryRetriever
```

## Code example

```py
# create base retriever object
base_retriever = vector_store.as_retriever(
    search_type="similarity",
    search_kwargs = {'k': 3}
)

# now create llm model for multi query retriever
llm_model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# create multi query retriever
multi_query_retriever = MultiQueryRetriever.from_llm(
    retriever=base_retriever,
    llm= llm_model
)

results = multi_query_retriever.invoke("How can I preserve previous chat messages in an LLM application?")
```

## Workflow to generate final result - 

1. MultiQuery Reteiever send query to LLM and generates multiple alternative queries.
4. Then each query is sent to base_retriever.
5. Each search can return up to 3 (k value) documents.
6. It combines the results and removes duplicate documents.

## How to get or print generated Queries 

To see the queries generated by MultiQueryRetriever, We need to enable `logging`.

MultiQueryRetriever API doesn't expose them as a separate return value. Logging is the simplest way to inspect them without modifying the retriever.

```py

import logging

logging.basicConfig()
logging.getLogger("langchain_classic.retrievers.multi_query").setLevel(logging.INFO)
```
------

# Contextual Compression Retriever

The Contextual Compression Retriever in LangChain is an advanced retriever that improves retrieval quality by `compressing documents after retrieval` - keeping only the relevant content based on the user's query.

## Query:

'What is photosynthesis?"

Retrieved Document (by a traditional retriever):

"The Grand Canyon is a famous natural site.
Photosynthesis is how plants convert light into energy.
Many tourists visit every yeat."

**Problem:**

. The retriever returns the entire paragraph
. Only one sentence is actually relevant to the query
. The rest is irrelevant noise that wastes context window and may confuse the LLM

**What Contextual Compression Retriever does:**

Returns only the relevant part, e.g.
"Photosynthesis is how plants convert light into energy."

## How It Works

1. Base Retriever (e.g., FAISS, Chroma) retrieves N documents.
2. A compressor (usually an LLM) is applied to each document.
3. The compressor keeps only the parts relevant to the query.
4. Irrelevant content is discarded.

## When to use

. Your documents are long and contain mixed information
. You want to reduce context length for LLMs
. You need to improve answer accuracy in RAG pipelines

## Package required - 

langchain-classic langchain-community

## LLMChainExtractor

`LLMChainExtractor` asks the LLM to extract the relevant parts of each candidate document.

LLMChainExtractor can be relatively expensive because it calls the LLM for compression. Also, the output may be empty if no relevant passage is found, and extraction quality depends on the model.

## Code

```py
from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_community.vectorstores import FAISS
from langchain_classic.retrievers.document_compressors import LLMChainExtractor

# create base retriever object
base_retriever = vector_store.as_retriever(
    search_type="similarity",
    search_kwargs = {'k': 2}
)

# LLMChainExtractor
compressor = LLMChainExtractor.from_llm(llm_model)

compression_retriever = ContextualCompressionRetriever(
    base_retriever=base_retriever,
    base_compressor=compressor # In Multi query we paas LLm direct here but it takes compressor.
)

query = "What is Photosynthesis"

results = compression_retriever.invoke(query)

for doc in results:
'''
Photosynthesis is the process by which green plants convert sunlight into energy.
The chlorophyll in plant cells captures sunlight during photosynthesis.
'''

# Note - So It did not return complete paragraph from documents but only specific line from each document.
```
# RAG in LangChain

## 1. What is RAG?

RAG is architecture that contains below three components - 

- `Retrieval`: Find relevant information from documents, files, databases, or other sources.
- `Augmented`: Add that retrieved information to the context provided to the model.
- `Generation`: The model uses that context to generate an answer.

**The key idea: instead of relying only on what the model learned during training, we give it relevant information at the time of the question.**

## 2. What problem does RAG actually solve?

There are four major problems RAG helps address.

| Problem                                          | How RAG helps                                                         |
| ------------------------------------------------ | --------------------------------------------------------------------- |
| The LLM doesn't know your private data           | Retrieves information from your own documents and systems             |
| The LLM's knowledge may be outdated              | Retrieves newer information from an updated source                    |
| Sending every document to the LLM is impractical | Retrieves only selected relevant sections                             |
| The LLM may invent unsupported answers           | Grounds answers in retrieved context, which can reduce hallucinations |

## 3. How does RAG fit into LangChain?

RAG is an **application pattern and LangChain provides the building blocks** you can combine to implement it.

---------------

### LangChain RAG architecture

A typical RAG application has two phases.

### Phase 1: Prepare your knowledge base (Document Ingestion) OR Indexing

Document Loaders: Read PDFs, text files, web pages, etc.

Text Splitters: Split large documents into smaller chunks.

Embedding Model + Vector Store : Represent chunks as vectors and store them for searching.

Knowledge base is ready

### Phase 2: Retriever + Generation

1\. Retriever: Find relevant document chunks for the question.

2\. Prompt Template: Combine the retrieved context with the question.

3\. Chat Model + Output Parser: Generate and format the answer.

---

# What is a Document Loader in LangChain?

A `Document Loader` is a `component` that reads data from a source and converts it into LangChain `Document` objects so that the data can be processed in a consistent way.

## What problem does it solve?

Each source (PDF, CSV Text, DB Files) has a different format and requires a different way to read it. Without a common structure, you would need to write separate extraction and processing logic for each format.

LangChain's document loaders simplify this by converting those sources into a common `Document` structure.

--------------------

# LangChain Document

Each LangChain `Document` has two main data attributes:

1. `page_content` — the actual text content.
2. `metadata` — information describing that content.

```py
from langchain_core.documents import Document

doc = Document(
    page_content="Employees are entitled to 12 casual leaves per year.",
    metadata={
        "source": "leave_policy.txt",
        "department": "HR",
        "year": 2026
    }
)

print(doc.page_content)
print(doc.metadata)
```

-----------------------------

# The four important Document Loaders

## A. TextLoader — load a `.txt` file

**Install package**: `langchain-community` - All loaders comes under this below package.

```py
from langchain_community.document_loaders import TextLoader

loader = TextLoader("company_policy.txt", encoding="utf-8") #encoding is optional
docs = loader.load() # return list of document objects

print(docs[0].page_content)
print(docs[0].metadata)
```

## B. PyPDFLoader — load a PDF

Required package - `lanchain-community` and `pypdf`

```py
from langchain_community.document_loaders import PyPDFLoader

loader = PyPDFLoader("company_policy.pdf")
docs = loader.load()
```

By default, `PyPDFLoader` generally creates one document per PDF page. The metadata includes the source and page number.


## PDF that have images, tables and layout - Loader

`UnstructuredPDFLoader`: pdf that contains scanned images, extract more structure patterns and understand element-based document extraction

`PyMuPDFLoader`: table extraction, image extraction, and layout-aware text extraction.

## `DirectoryLoader`

DirectoryLoader is used to **load multiple files from a directory (folder)** instead of loading each file individually.

```py
from langchain_community.document_loaders import DirectoryLoader, TextLoader

loader = DirectoryLoader(
    "company_docs/", # folder name
    glob="*.txt",  # type of files
    loader_cls=TextLoader, # PyPDFLoader # specifies how each selected file should be loaded.  
    loader_kwargs={"encoding": "utf-8"} # Passes additional arguments to `TextLoader`. 
)

docs = loader.load()

print("Total documents:", len(docs))
print(docs[0].page_content)
print(docs[0].metadata)
```
----

## load() vs lazy_load() method

### load()

- load everything at once.
- return a list of Document Object.
- load all documents immediately ito memory.
- use when number of documents are small or you want every document upfront before any processing.

### lazy_load()

- load document on demand
- return a `generator` of document object.
- Documents are not loaded at once, they are fetched one at a time as needed.
- Use when dealing with large number of documents or you want stream processing (chunking, embedding) without using lots of memory.

```py
loader = DirectoryLoader(
    path= "company_docs/",
    glob="**/*.pdf",
    loader_cls=PyPDFLoader
)

docs = loader.lazy_load()

print(docs) # <generator object DirectoryLoader.lazy_load at 0x0000023FB3584D30>

# use for loop on this docs object & this will print meta data once after load
for doc in docs:
    print(doc.metadata)
```

### Here's the sequence:

1. Create a generator: `lazy_load()` returns an iterator/generator-like object instead of a list of all documents.
2. Request the first document: When the `for` loop asks for the next item, the loader produces a document.
3. Process the document: Your code reads, prints, or otherwise processes that document.
4. Move to the next document: When the loop requests the next item, the loader continues and yields another document.
5. Memory management: If your code doesn't keep references to previous documents, they can become eligible for garbage collection after they're no longer needed.

------

## WebBaseLoader

A web-based document loader fetches content from a webpage and converts the extracted content into LangChain `Document` objects.

The official implementation fetches webpages and parses their HTML using **Beautiful Soup** `beautifulsoup4` library. 

`WebBaseLoader uses Beautiful Soup internally` to parse HTML, so we didn't explicitly call it in our code. But you need to install it.

```py
pip install -U langchain-community beautifulsoup4

from langchain_community.document_loaders import WebBaseLoader

loader = WebBaseLoader("https://example.com/") # provide public url of that webpage
docs = loader.load()

print(docs[0].page_content)
print(docs[0].metadata)
```
---

## CSVLoader

`CSVLoader` is a LangChain document loader that reads a CSV file and converts its rows into LangChain `Document` objects.

CSV stands for Comma-Separated Values. It's commonly used for product catalogs, customer records, transaction reports, and other tabular data.

### 2. Example CSV file

Suppose you have a file named `products.csv`:

```
id,name,description,price
101,Mouse,Wireless mouse,799
102,Keyboard,Mechanical keyboard,2499
103,Monitor,Full HD monitor,12999
```

Each row represents one product, and the first row contains the column names.

## 3. Load the CSV file

**Important:** CSVLoader reads each CSV row and converts it into a formatted text string. It doesn't simply copy the original comma-separated row.
```py
from langchain_community.document_loaders import CSVLoader

loader = CSVLoader("products.csv")

docs = loader.load()

print("Total documents:", len(docs)) #3

print(docs[0].page_content)
# id: 101
# name: Mouse
# description: Wireless mouse
# price: 799

print(docs[0].metadata)
# {'source': 'products.csv', 'row': 0}

# Print only single column name from each row - 

for row in docs:
    line = row.page_content.splitlines()
    for item in line:
        if item.startswith('name:'):
            print(item)
# name: Mouse
# name: Keyboard
# name: Monitor
```

```py
loader = CSVLoader(
    file_path="products.csv",
    encoding="utf-8" # If your CSV contains special characters or non-English text
    metadata_columns=["id"] # If you want product ID in metadata as well then use metadata_columns
)
```
---------

# Text Splitters

Since you've learned Document Loaders, the next step in the RAG pipeline is Text Splitters.

## What is a Text Splitter?

A text splitter divides a large document into smaller pieces called chunks.

Document Loader - Loads the PDF into Document objects

Text Splitter - Divides document content into chunks

## Why do we need it?

- LLMs have limits on how much text they can process in one request.
- Smaller chunks help retrieval find information relevant to a question.
- Chunks can be embedded and stored in a vector store individually.

One important point: a text splitter usually splits the `page_content` of a `Document` and preserves its metadata in the resulting chunks.

# RecursiveCharacterTextSplitter

The most commonly used splitter is `RecursiveCharacterTextSplitter`.

| Parameter         | Meaning                                                |
| ----------------- | ------------------------------------------------------ |
| `chunk_size`      | Maximum target size of each chunk                      |
| `chunk_overlap`   | Number of characters repeated between adjacent chunks  |
| `length_function` | Function used to measure chunk size; defaults to `len` |
| `separators`      | Boundaries used to decide where to split text          |


**Its default separator order is:**

`\n\n` 1\. Paragraphs - Try splitting at blank lines.

`\n` 2\. Lines - If still too large, try newlines.

`" "` 3\. Words - If still too large, try spaces.

`""` 4\. Characters - As a last resort, split between characters.

Let's understand these with Python.

## First practical example

Install the current text-splitter package if you don't have it:

```py
pip install -U langchain-text-splitters

# -U in a pip command means upgrade.
# It tells pip to install the package and upgrade it to the latest compatible version if an older version is already installed.
```

Create a simple example:

```py
from langchain_text_splitters import RecursiveCharacterTextSplitter

text = """
Python is a programming language.
It is widely used for AI and machine learning.
LangChain helps developers build applications with LLMs.
Text splitting is an important step in RAG.
"""

splitter = RecursiveCharacterTextSplitter(
    chunk_size=60,
    chunk_overlap=10 # tries to retain 10 characters from the preceding chunk where applicable.
)

chunks = splitter.split_text(text)

for index, chunk in enumerate(chunks, start=1):
    print(index, chunk)
```

Here, `split_text()` takes a string and returns a list of strings.

- `chunk_size=60`: aims to keep each chunk within 60 characters.
- `chunk_overlap=10`: tries to retain 10 characters from the preceding chunk where applicable.

The exact chunks depend on the text and the splitter's boundary logic.

## 4. What is chunk overlap, and why do we need it?

Imagine a sentence gets split at a boundary:

Without overlap

```
['The employee can request a refund within 30', 'days of purchasing the product.']
```

With overlap

```
['The employee can request a refund within 30 days', 'within 30 days of purchasing the product.]
```

Overlap helps preserve context between chunks. The example above is illustrative; actual overlap is based on character counts and split boundaries.

## 5. Split LangChain Documents

In real RAG applications, you'll often split the `Document` objects returned by your loaders, rather than manually splitting strings.

```py
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

loader = TextLoader("company_policy.txt", encoding="utf-8")
documents = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

chunks = splitter.split_documents(documents)

print("Original documents:", len(documents))
print("Total chunks:", len(chunks))

print(chunks[0].page_content)
print(chunks[0].metadata)
```

------------

## create_documents() method

`RecursiveCharacterTextSplitter` provides `create_documents()` as well as `split_text()`.

###  `split_text()` vs `create_documents()`

| Method               | Input           | Output                               |
| -------------------- | --------------- | ------------------------------------ |
| `split_text()`       | A string        | List of text strings                 |
| `create_documents()` | List of strings | List of LangChain `Document` objects |

```py
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

# Since `transcript_full_string` is a single string, wrap it in a list:

documents = text_splitter.create_documents([transcript_full_string])
```

Each `Document` contains:

- `page_content` — the text of that chunk.
- `metadata` — additional information, such as source information if provided.

### Can we add metadata?

Yes! You can pass metadata for the original text, and it will be copied to each generated document.

```py
documents = text_splitter.create_documents(
    [transcript_full_string],
    metadatas=[{"video_id": "YOUR_VIDEO_ID"}]
)
```
--------

# `CharacterTextSplitter` 

`CharacterTextSplitter` splits text using one specific separator that you choose.

For example, you can tell it to split text wherever it finds:

- `"\n\n"` — a blank line, usually separating paragraphs.
- `"\n"` — a newline.
- `" "` — a space.
- `","` — a comma.

Its default separator is `"\n\n"`. You can also configure `chunk_size` and `chunk_overlap`.

**The key difference is that it doesn't automatically try other separators when the chunks are too large.**

## Code example: `CharacterTextSplitter`

```py
from langchain_text_splitters import CharacterTextSplitter

text = '''
Python is a programming language.

It is widely used for AI and machine learning.

LangChain helps developers build applications with LLMs.
'''

splitter = CharacterTextSplitter(
    separator="\n\n",
    chunk_size=60,
    chunk_overlap=0
)

chunks = splitter.split_text(text)

for i, chunk in enumerate(chunks, start=1):
    print(f"Chunk {i}:")
    print(chunk)
    print("---")
```

How it works:

1. It looks for `"\n\n"` in the text.
2. It splits the text at those boundaries.
3. It combines the resulting pieces into chunks, `trying` to respect `chunk_size`.
4. If one piece between separators is too large, it can still produce a chunk larger than `chunk_size`.

That last point is important: `chunk_size=60` is not a guarantee that every chunk will be at most 60 characters.

-------

# Difference `RecursiveCharacterTextSplitter` & `CharacterTextSplitter`

The main difference is what happens when a piece of text is larger than `chunk_size`.

## 1. `CharacterTextSplitter` — one separator

Suppose you configure it with `separator="\n\n"`.

It only uses blank lines as splitting boundaries. If a paragraph is too large, it doesn't automatically try splitting it at spaces or individual words.

Input text — one long paragraph

## 2. `RecursiveCharacterTextSplitter` — multiple separators

It starts with larger, natural boundaries. If a piece is still too large, it tries smaller boundaries.

For the same input and same chunk_size, it can split at spaces to create smaller chunks.

-------

# RecursiveCharacterTextSplitter.from_language() -  Code files, MD files etc.

In RAG, you may load different kinds of files: 

**Python code, JavaScript/TypeScript, Markdown (`.md`), HTML, PDFs**, and plain text. Although `RecursiveCharacterTextSplitter` can split all of them, the best splitting strategy depends on the document's structure.

## Code examples

For code, use `RecursiveCharacterTextSplitter.from_language()` to load a language-specific separator configuration.

```py
python_splitter = RecursiveCharacterTextSplitter.from_language(
    Language.PYTHON, #  Language.TS, 
    chunk_size=500, 
    chunk_overlap=50
)

# For Markdown files
md_splitter = RecursiveCharacterTextSplitter.from_language(
    Language.MARKDOWN, chunk_size=500, chunk_overlap=50
)
#rest code is same.
```

**What's different here?**

The Python-specific separator list prioritizes `boundaries` such as class and function definitions before falling back to generic boundaries.

-----

# MarkdownTextSplitter - Seperate for MD files

Although we can split mark down document with RecursiveCharacterTextSplitter.from_language(Language.MARKDOWN), But still we have seperate splitter for that.

Markdown contains headings, paragraphs, lists, and code blocks. This uses `Markdown-specific separators` with recursive splitting.

```py
from langchain_text_splitters import MarkdownTextSplitter

splitter = MarkdownTextSplitter(
    chunk_size=200,
    chunk_overlap=20,
)
```
--------

# LangChain: Semantic-Based Text Splitter

The main idea is simple: instead of splitting text after a fixed number of characters, split it `when the meaning or topic changes`.

**A semantic splitter tries to keep related content together** and identify where the topic changes.

## The five steps behind semantic splitting

**1 Divide the document into small units:** The splitter first separates the document into sentences or other small text units.

**2 Generate embeddings**: Each text unit is converted into an embedding — a numerical representation of its meaning.

**3 Compare neighboring text units:** The splitter compares the meaning of nearby sentences using their embeddings.

**4 Determine the semantic-change threshold:** This is where parameters such as `standard_deviation` and `percentile` come into play. They help determine how large a change in meaning must be before the splitter treats it as a potential boundary.

**5 Create the final chunks:** The splitter joins neighboring text units until it reaches a detected semantic boundary. The resulting chunks aim to preserve related ideas together, making them more useful for downstream retrieval in a RAG application.

------

**Standard deviation** is a mathematical measure that tells us how much the values in a dataset are `spread out from their average (mean)`.

- Low standard deviation: Values are close to the average.
- High standard deviation: Values are spread far from the average.

----------

## Code Implementation 

```py
from langchain_experimental.text_splitter import SemanticChunker
from langchain_google_genai import GoogleGenerativeAIEmbeddings

model = GoogleGenerativeAIEmbeddings(model='gemini-embedding-001', google_api_key=GOOGLE_API_KEY)

vector = model.embed_query(content)
print("Total embedding vectors:", len(vector)) #Total embedding vectors: 3072

splitter = SemanticChunker(embeddings=model, breakpoint_threshold_type="standard_deviation", breakpoint_threshold_amount=1)

chunks = splitter.create_documents([content])

print('total chunks length', len(chunks)) #2

for i, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {i}:")
    print(chunk.page_content)

# Below chunks with breakpoint_threshold_amount=1

Chunk 1:
Python is a programming language used to build applications, automate tasks, and process data. Python supports lists, dictionaries, functions, and classes. Cricket is a bat-and-ball sport played between two teams.

Chunk 2:
The environment includes forests, rivers, oceans, air, and living organisms. Planting trees, reducing plastic waste, and conserving water help protect natural resources. 

# Below chunks with breakpoint_threshold_amount=0.5

Chunk 1:
Python is a programming language used to build applications, automate tasks, and process data. Python supports lists, dictionaries, functions, and classes. Cricket is a bat-and-ball sport played between two teams.

Chunk 2:
The environment includes forests, rivers, oceans, air, and living organisms.

Chunk 3:
Planting trees, reducing plastic waste, and conserving water help protect natural resources. 
```

## breakpoint_threshold_amount

Lower value = more splits.   
Higher value = fewer splits, generally.

-----

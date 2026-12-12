
## Question - exponential backoff

> *Write a Python function that retries an API call when it fails, using an exponential backoff strategy.*

`Exponential Backoff` is a retry strategy in which we gradually `increase the waiting time after each failed API call`.

```
Formula > delay = base_delay * (2 ** attempt)

- * → Multiplication
- ** → Power (exponentiation)

```

```py
import time
import requests

def retry_api(url, max_retries=3, base_delay=1):

    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()

        except requests.RequestException as e:
            print(f"Attempt {attempt + 1} failed: {e}")

            if attempt == max_retries - 1:
                raise # raise rethrows the current exception. It stops execution and passes the error to the calling function.

            delay = base_delay * (2 ** attempt)
            time.sleep(delay)

# Usage
result = retry_api("https://api.example.com/data")
print(result)
```

Let's understand the approach of the retry function step by step.

1\. **Define the function:** Accept the API URL, maximum retry attempts (`max_retries`), and initial delay (`base_delay`).  
2\. **Loop through retries:** Use a `for` loop to make API calls up to the maximum retry limit.  
3\. **Make API call:** Use `requests.get()` to call the external API.  
4\. **Check response:** Use `raise_for_status()` to detect HTTP errors. If successful, return the JSON response.  
5\. **Handle exceptions:** Use `try-except` to catch API failures such as timeouts and connection errors.  
6\. **Check retry limit:** If the maximum retry attempts are reached, raise the exception and stop execution.  
7\. **Calculate delay:** Use exponential backoff to increase the waiting time after each failure.  
8\. **Wait and retry:** Use `time.sleep()` to wait before making the next API call.

---------

## Question - Cache management

> *Implement a simple caching mechanism that returns the cached response instead of calling the LLM API again for the same query.*

```py
cache = {} # Create an empty dictionary to store query-response pairs.

def ask_llm(query):
 
    if query in cache:
        print("Returning cached response")
        return cache[query]

    print("Calling LLM API...")
    response = llm.invoke(query)  # Actual LLM call

    # 3. Store response in cache
    cache[query] = response
    return response

# Example
answer1 = ask_llm("What is RAG?")
answer2 = ask_llm("What is RAG?")
```

-------------

## Question - Rate Limiting

> *Write a Python function to limit the number of API requests within a given time window.*

"Write a Python function to implement rate limiting that allows a maximum of 5 API requests within 60 seconds. If the limit is reached, the function should prevent further requests until the time window resets."

```py
import time
from collections import deque

# requests = [] - We are not using list here because removing from start in List takes O(n).
requests = deque() # - deque takes O(1) when removing from starting.

def rate_limiting(max_requests = 5, time_window = 60):
    current_time = time.time() # get current time
    
    # Check for first request and if that's time is >= time window - remove that
    # After removing 0th, second element will become first, so again check for 0th element..
    # Loop terminate incase 0th element time is with in timeframe.

    while requests and (current_time - requests[0]) >= time_window:
        #requests.pop(0)
        requests.popleft()
    
    if len(requests) < max_requests:
        requests.append(current_time)
        return True # request allowed
    else:
        return False # request rejected
   
# try with 7 requests - 
for rq in range(7):
    if rate_limiting(): # returning True from function
        print('request allowed')
    else:
        print('request rejected')

request allowed
request allowed
request allowed
request allowed
request allowed
request rejected
request rejected

```
------------------------------------

## Question - asyncio

> *Write a function to process multiple LLM API calls concurrently using asyncio*

```py
import asyncio

async def call_llm(query):
    # answer = await llm.invoke(query)
    await asyncio.sleep(2) # asynchronous sleep
    return f'This is response for query {query}'

async def process_queries(queries):
    tasks = []
    for query in queries:
        tasks.append(call_llm(query))
        
    results = await asyncio.gather(*tasks)
    return results # return list of responses
    
async def main():
    queries = ['What is RAG?', 'What is Python?', 'What is LLM?']
    responses = await process_queries(queries)
    for response in responses:
        print(response)

asyncio.run(main())
```

`call_llm(query)` - creates a coroutine object.

**Why not used await before call_llm(query) ?**

The reason is that we want to collect coroutine objects first and execute them concurrently using asyncio.gather(), rather than waiting for each call individually.

```
We avoid await inside the loop because it would make API calls sequential. Instead, we collect coroutine objects and pass them to asyncio.gather() to achieve concurrency.
```

`asyncio.gather()` - returns results in the same order as the input tasks, not necessarily the order in which they finish.  
`Why use await before gather()`  - wait for completion and retrieve all results.   
`*` = unpacking the list.  

Note -  **asyncio.gather() does both**: schedules/runs the coroutine calls concurrently and collects their results.

In below code - gather() schedules them to run concurrently. The event loop manages their execution. await waits until both complete. gather() returns their results as a list.
```
results = await asyncio.gather(
    call_llm("What is RAG?"),
    call_llm("What is LangChain?")
)
```

## Diff between time.sleep() vs asyncio.sleep()

The main difference is that time.sleep() blocks the execution thread, whereas asyncio.sleep() allows other asynchronous tasks to run while waiting.

| Feature          | `time.sleep()`            | `asyncio.sleep()`       |
| ---------------- | ------------------------- | ----------------------- |
| Type             | Synchronous               | Asynchronous            |
| Blocks thread    | Yes                       | No                      |
| Requires `await` | No                        | Yes                     |
| Works with       | Normal functions          | Async functions         |
| Best for         | Simple synchronous delays | Async API calls and I/O |

----------------------------

## Question - Data Preprocessing

> *Write a function to remove duplicate documents based on their content before generating embeddings*

Here we will `use document's content as Key` to store in Dictonary. But in real production example we dont save document with content as Key.

```py
docs_storage = {}
def generate_embedding(content):
    return [0.11, 0.23, 0.45, 0.90, 0.79]

def process_doc(document):
    key = document['content']
    if key not in docs_storage:
        docs_storage[key] = generate_embedding(key)
    else:
        return 'Doc with same content already existed'
    
    return f"Doc with Id {document['id']} processed"
   

documents = [
    {"id": 1, "content": "What is Retrieval Augmented Generation?"},
    {"id": 2, "content": "What is LangChain?"},
    {"id": 3, "content": "What is Retrieval Augmented Generation?"},
    {"id": 4, "content": "What is RAG?"}
]

for doc in documents:
    print(process_doc(doc))
    
print(docs_storage)
```

### Lets solve above duplicate-document problem using SHA 256 Hashing Algorithm

**What is SHA-256?**

`SHA-256 is a cryptographic hashing algorithm` that converts input data (like document text) into a `fixed-length 256-bit` hash (64 hexadecimal characters).

```py
import hashlib # inbuilt package

content = "What is RAG?"

# Generates the SHA-256 hash object of fixed length of 256 bit.
content_hash = hashlib.sha256(content.encode('utf-8')).hexdigest()

print(content_hash) # 59179138f99ea959d9d23f80f3c64ce6457c389ebf49c98ca338d3d5bc6254dc
print(content_hash) # same output as above
```

`content.encode('utf-8')` - Converts string into bytes because SHA-256 accepts bytes  
`hashlib.sha256()` - Generates the SHA-256 hash object.  
`.hexdigest()`	- Converts the resulting hash into a readable hexadecimal string.

**Now lets solve our problem -**

```py
import hashlib

docs_storage = {}

def process_doc(document):
    content = document['content']

    content_hash = hashlib.sha256(
        content.encode('utf-8')
    ).hexdigest()

    if content_hash not in docs_storage:
        docs_storage[content_hash] = generate_embedding(content)
    else:
        return 'Doc with same content already existed'

    return f"Doc with Id {document['id']} processed"
```


---------------------

## Question - Conversational Memory

> *Write a function to maintain only the last N conversation messages in chat memory*

```py

chat_list = [] # used a list
def chat_messages(message, messages_count = 3):
    if len(chat_list) >= messages_count:
         chat_list.pop(0) # remove older message
         
    chat_list.append(message)
    

def main():
    messages = ['Hello', "How are you", "I am fine", 'Thankyou', 'What about you?']
    for message in messages:
        chat_messages(message)
    print(chat_list)
    
main()
```

## Solve above problem with best way using deque

For production code, you could use `deque` with maxlen. `When the deque reaches its maximum length, adding a new message automatically removes the oldest one.`

```py
from collections import deque

chat_list = deque(maxlen=3)

def chat_messages(message):
    chat_list.append(message)
```


--------------------------------

## Question - Structured Output / Validation

> *Write a function to validate LLM JSON output against a predefined schema*

```py
from pydantic import BaseModel, Field, ValidationError
import json

class ProductSchema(BaseModel):
    name: str = Field(description="Product name")
    price: float = Field(description="Product price")
    available: bool = Field(description="Product availability")

def call_llm(query):
    return '{"price": 34000, "available": true}'

def validate():
    llm_response = call_llm("Tell me details of AC")
    try:
        parsed_response = json.loads(llm_response)
        ProductSchema.model_validate(parsed_response) # validate
        return "Output successfully validated"
    except json.JSONDecodeError:
        return "Invalid JSON response"
    except ValidationError as e:
        return "Output does not match predefined schema"

print(validate()) # Output does not match predefined schema

If response - '{"name": "AC", "price": 34000, "available": true, "dealer": "ForestCart"}'
Then - 'Output successfully validated'

By default, Pydantic ignores extra fields that are not defined in your schema.
```

```py
# You don't need to create an empty schema object. Use the class directly for validation.
schema = ProductSchema()
```

### For strict LLM output validation

Use `ConfigDict(extra="forbid")`.

```py
from pydantic import BaseModel, ConfigDict

class ProductSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    price: float
    available: bool
```

For strict LLM output validation, `extra="forbid" is often useful` when you want the response to follow the exact predefined schema.

So for  Extra field like dealer → It will raise Validation error.

**Pydantic supports three extra-field behaviours:**

```
Configuration	        Behaviour
ignore (default)	    Ignores extra fields
forbid	                Rejects extra fields
allow	                Accepts and stores extra fields
```

-------------------------------------------------------

## Question -  Multi Model Routing

> *Write a python Code route to different LLM based on Query Complexity.*

There are Three ways to implement Routing Layer. Rule based. ML Library based and LLM based. Below we have implemented a Rule based multi router strategy.

```py

from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI

# Model 1: Local model
local_llm = ChatOllama(model="llama3.1:8b", temperature=0)
# Model 2: Cloud model
cloud_llm = ChatOpenAI(model="gpt-4o", temperature=0)

# Router function
def route_query(query):
    complex_keywords = ["analyze", "compare", "architecture", "reasoning", "explain in detail", "evaluate"]
    query_lower = query.lower()

    if any(keyword in query_lower for keyword in complex_keywords):
        return cloud_llm

    return local_llm

# Main function
def ask_question(query):
    selected_model = route_query(query)
    response = selected_model.invoke(query)
    return response.content

# Examples
print(ask_question("What is Python?"))
print(
    ask_question(
        "Analyze the differences between RAG and fine-tuning "
        "and explain their architecture in detail."
    )
)
```

**Understanding**

```py
any(keyword in query_lower for keyword in complex_keywords):

# Above line is shorter way to write below code - 

found = False

for keyword in complex_keywords:
    if keyword in query_lower:
        found = True
        break

print(found)

```

------------------------------------


## Question - Inverted Index

Write a Python function that takes a list of text documents and returns a dictionary where:
- Each key represents a unique word.
- Each value contains a list of document indices in which that word appears.

```py
# Input - List of documents

documents = [
    "Python is a programming language",
    "Python is used in AI",
    "AI uses Python and machine learning"
]

# Below is Output format - 

{
    "python": [0, 1, 2],
    "is": [0, 1],
    "a": [0],
    "programming": [0],
    "language": [0],
    "used": [1],
    "in": [1],
    "ai": [1, 2],
    "uses": [2],
    "and": [2],
    "machine": [2],
    "learning": [2]
}
```
```py
doc_wording_index = {}
def create_inverted_index(documents):
    for doc_index, doc in enumerate(documents):
        words = doc.lower().split() # convert to lower and split
        for word in words:
            if word in doc_wording_index: 
                doc_wording_index[word].append(doc_index) # append doc index where that word appear
            else:
                doc_wording_index[word] =  [doc_index] # push doc index as a list
    return doc_wording_index

results = create_inverted_index(documents)
print(results)
```

```
# Result - 
{'python': [0, 1, 2], 'is': [0, 1], 'a': [0], 'programming': [0], 'language': [0], 'used': [1], 'in': [1], 'ai': [1, 2], 'uses': [2], 'and': [2], 'machine': [2], 'learning': [2]
}
```

### Followup Question -

**How would you handle punctuation so that "Python", "Python.", and "Python!" are treated as the same word?**

We can use `Python's string.punctuation` and `str.translate()` to remove punctuation before splitting the document into words.

```py
import string

def create_inverted_index(documents):
    index = {}

    # Create translation table to remove punctuation
    translator = str.maketrans("", "", string.punctuation)

    for doc_index, document in enumerate(documents):
        # Convert to lowercase and remove punctuation
        cleaned_text = document.lower().translate(translator)

        words = cleaned_text.split() # get cleaned words without any syntex

        for word in words:
            if word not in index:
                index[word] = []

            if doc_index not in index[word]:
                index[word].append(doc_index)

    return index
```

`string.punctuation` - This gives us all the common punctuation characters available in Python.  
`str.maketrans()` - It creates a translation table that tells Python which characters to remove or replace.  

You will get the same translator dictionary for every sentence because the translator is not created from your sentence. It is created from Python's predefined punctuation characters.

```py
# Syntax - 
str.maketrans("old", "new", "remove")
```

`translate()` - Now apply that translation table to our sentence. - It will remove all puncutations, Syntexes from data.

**Example to understand -**

```py
import string

text = "Python!@#?"
translator = str.maketrans("", "", string.punctuation)
cleaned_text = text.translate(translator) # Python
words = cleaned_text.lower().split()
print(words)
```

-------------------

## Question - Cancel request after a timeout

Write an asynchronous Python function that accepts multiple prompts, sends them to different LLM models concurrently, and returns their responses. If any LLM request takes more than `30 seconds, cancel that request` without blocking the other requests. Use `asyncio`.


```py
import asyncio

# Simulated LLM API call
async def call_llm(prompt):
    await asyncio.sleep(5)
    return f"Response for: {prompt}"

async def process_prompt(prompt):
    try:
        response = await asyncio.wait_for(call_llm(prompt), timeout=30)
        return { "response": response, "status": "success" }
    except asyncio.TimeoutError:
        return { "response": None, "status": "timeout" }

async def process_multiple_prompts(prompts):
    tasks = [
        process_prompt(item)
        for item in prompts
    ]
    results = await asyncio.gather(*tasks) # concurrent call of APIS and collect responses
    return results

# Execute
prompts = ["Explain RAG", "Explain LangGraph",  "Explain embeddings"]
results = asyncio.run(process_multiple_prompts(prompts))
print(results)
```

**Lets try to change timeout value to 3 seconds only -**

Output- (Request which are not completed with in time - that only raised Error), As this is hardcoded code so we can see each request failed.

```
[{'response': None, 'status': 'timeout'}, {'response': None, 'status': 'timeout'}, {'response': None, 'status': 'timeout'}]
```

-----------------

## Question - Implement Text Chunking with Overlap

Write a Python function that takes a large text document, splits it into smaller chunks based on a specified chunk_size and overlap and return list of chunks.

```py
# Input 
text = "ABCDEFGHIJKLMNO"
chunk_size = 6
overlap = 2

# Output
[
    "ABCDEF",
    "EFGHIJ",
    "IJKLMN",
    "MNO"
]
```

```py
def split_text(text, chunk_size, overlap):
    if chunk_size <= 0: # edge case
        raise ValueError("Chunk size must be positive")
    if overlap < 0 or overlap >= chunk_size: # edge case
        raise ValueError("Overlap must be between 0 and chunk_size")

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size # Update end as well, because end pointer will move based on start.
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap # Update start: adding chunk_size and overlap.
    return chunks

text = "ABCDEFGHIJKLMNO"
result = split_text(text, chunk_size=6, overlap=2)
print(result)
```
--------------

## Question - Find Cosine Similarity

Write a Python function that takes a query embedding and a list of document embeddings, `calculates the cosine similarity` between the query and each document, and returns the top 3 most relevant documents based on similarity scores.

```py
# Input (Below is embedding of asked query)
query = [1, 2, 3]

# Below is embedding list of documents
documents = [
    [1, 2, 3],  # Document 0
    [2, 1, 2],  # Document 1
    [5, 6, 7]   # Document 2
]
```

**First You must know formila of Coshine Similarity -**

```
Simiarity = A * B / |A| * |B|

Similarity =  (Dot product of two embedding List) /  Magnitude of First Embedding * Magnitude of second embedding
```

```py
import math

# First Calculate Dot product of two embeddings
def prod(a, b):
    result = sum((a[i] * b[i]) for i in range(len(a)))
    return result
    '''
    # Above is List comprehension way. and Below is normal way.
    result = 0
    for i in range(len(a)):
        result = result + (a[i] * b[i])
    '''

# Second - Find Magnitude of a list

# Formula = Square Root of (Sum of square of each items of list)

def magnitude(list):
    list_sum = sum(value * value for value in list)
    return math.sqrt(list_sum)

# Write function to get coshine similarity result

def coshine_similarity(list_a, list_b):
    return  prod(list_a, list_b) / (magnitude(list_a) * magnitude(list_b))

# Now write main function

def find_relevent_docs(query, documents, top_k):
    similarity_list = []
    for doc in documents:
        cs = coshine_similarity(query, doc)
        similarity_list.append((doc, cs))
    
    # sorted list because we need higher score document
    sorted_list = sorted(similarity_list, key=lambda x: x[1], reverse=True)
    # [([1, 2, 3], 1.0), ([5, 6, 7], 0.9683296637314885), ([2, 1, 2], 0.8908708063747479)]
    
    return [item[0] for item in sorted_list[:top_k]]

print(find_relevent_docs(query, documents, 2))  # [[1, 2, 3], [5, 6, 7]]
```

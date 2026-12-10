
## Question - exponential backoff

> *Write a Python function that retries an API call when it fails, using an exponential backoff strategy.*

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
    
    # remove all older requests from 60 seconds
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

Above line is shorter way to write below code - 

found = False

for keyword in complex_keywords:
    if keyword in query_lower:
        found = True
        break

print(found)

```
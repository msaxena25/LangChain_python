# Logging in Python

## How to create logging config

```py
import logging

logging.basicConfig(
    level=logging.INFO,
    filename="app.log",
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

logger = logging.getLogger(__name__)
logger.info("Application started")
```

## format

The format is customizable.

```py
format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"

OR

format="%(levelname)s - %(message)s"

# 2026-10-23 15:30:10,123 - INFO - retriever - Documents loaded successfully
```

Let's break it down.

| Format field    | Meaning                              | Example                         |
| --------------- | ------------------------------------ | ------------------------------- |
| `%(asctime)s`   | Date and time                        | `2026-10-23 15:30:10,123`       |
| `%(levelname)s` | Logging level                        | `INFO`, `ERROR`, `WARNING`      |
| `%(name)s`      | Logger's name, often the module name | `retriever`                     |
| `%(message)s`   | The message you pass to the logger   | `Documents loaded successfully` |

----

## What does `level` mean?

It tells Python which log messages to record, based on their severity.

| Level      | Meaning                                        |
| ---------- | ---------------------------------------------- |
| `DEBUG`    | Detailed information for debugging             |
| `INFO`     | Normal application progress                    |
| `WARNING`  | Something unexpected, but the app can continue |
| `ERROR`    | An operation failed                            |
| `CRITICAL` | A very serious problem                         |

For example, if you set `level=logging.WARNING`, Python records `WARNING`, `ERROR`, and `CRITICAL` messages, but ignores `DEBUG` and `INFO`.

**Default:** If you dont provide level, By default, the root logger's threshold is `WARNING`.

----

## How to use?

### Without logging

```py
def greet(name):
    print(f"Hello, {name}")

greet() # called without argument
```

Python raises a `TypeError` because the required `name` argument is missing.

### With logging

The important point is that the error happens when you call the function, so put the function call inside a `try-except` block.

```py
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def greet(name):
    print(f"Hello, {name}")

try:
    greet()
except TypeError:
    logger.exception("Failed to call greet()")
```

The log will contain a message similar to:

```py
ERROR:__main__:Failed to call greet()
Traceback (most recent call last):
...
TypeError: greet() missing 1 required positional argument: 'name'
```

`logger.exception()` records the error message and traceback, helping you identify where and why the error occurred.

-----------

## How to choose the logging level

- `INFO`: normal milestones in the workflow.
- `DEBUG`: detailed internal steps.
- `WARNING`: an unexpected result that the application can handle.
- `EXCEPTION`: an operation failed; log the traceback and re-raise the error.

`logger.exception()` is a convenient way to log an error with its traceback inside an exception handler. You don't need to use it for every exception if you already log the same failure at another layer.

## The practical rule developers follow

| Ask yourself                                                | Choose     |
| ----------------------------------------------------------- | ---------- |
| Do I need detailed diagnostic information?                  | `DEBUG`    |
| Is this normal, useful progress?                            | `INFO`     |
| Is something unusual, but recoverable?                      | `WARNING`  |
| Did an operation fail?                                      | `ERROR`    |
| Is the application or a critical service in severe trouble? | `CRITICAL` |

-------

## Key differences print vs logging

| Feature                                | `print()`               | `logging`                                       |
| -------------------------------------- | ----------------------- | ----------------------------------------------- |
| Display a message                      | Yes                     | Yes, when configured                            |
| Severity levels                        | No built-in levels      | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` |
| Timestamp and severity in each message | Must implement yourself | Configurable                                    |
| Save messages to a file                | Requires extra code     | Built-in file handlers                          |
| Filter messages by severity            | Must implement yourself | Built in                                        |
| Include exception traceback            | Requires extra code     | `logger.exception()`                            |
| Control output across multiple modules | Requires your own setup | Centralized configuration                       |

-----

## Configure logging at the application level

This gives you centralized configuration and makes it easier to identify which file produced each log message.

### 1. Recommended project structure

In `main.py`: at the application level

```py
import logging

logging.basicConfig(
    level=logging.INFO,
    filename="app.log",
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# getLogger(__name__) — create a named logger for a module.
logger = logging.getLogger(__name__)
logger.info("Application started")
```

This configures the root logger and its default file handler.

### 2. Create a logger in each Python file

In `document_loader.py`, or any file :

```py
import logging

logger = logging.getLogger(__name__) # this line is important

def load_documents():
    logger.info("Loading documents")
    # Document loading logic
```

------

# Asynchronous Programming in Python

Python provides:

- `async` – declares an asynchronous function.
- `await` – waits for an asynchronous operation to complete without blocking the event loop.
- `asyncio` – Python's built-in library for asynchronous programming.

```py
import asyncio

async def task1():
    await asyncio.sleep(3)

async def task2():
    await asyncio.sleep(2)

async def main():
    await asyncio.gather(task1(), task2())

asyncio.run(main())
```

### asyncio.gather():

it does both tasks -  schedules/runs the coroutine calls concurrently and collects their results.

In below code - gather() schedules them to run concurrently. The event loop manages their execution. await waits until both complete. gather() returns their results as a list.

```py
results = await asyncio.gather(
    call_llm("What is RAG?"),
    call_llm("What is LangChain?")
)
```

### asyncio.wait_for()

Python provides asyncio.wait_for() `to set a timeout` for an asynchronous operation. If a request does not completed with in set timeout limit, then it cancel the task and raise `TimeoutError`.

```py
try:
    await asyncio.wait_for(call_llm(), timeout=30)
except asyncio.TimeoutError:
    print("Request cancelled: Timeout exceeded 30 seconds")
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

---------

# What is an Event Loop?

The Event Loop is one of the most important concepts in Python asynchronous programming (asyncio).

The event loop is like a `task manager` that decides which asynchronous task should run next.

**The basic working process:**

1. Event loop receives asynchronous tasks.
2. It starts executing a task.
3. If the task reaches an await and needs to wait, it suspends that task.
4. The event loop executes another ready task.
5. When the awaited operation completes, the suspended task becomes ready again.
6. The event loop resumes it.
7. It continues until all required tasks are completed.


------------

# Python - memory management

Unlike languages such as C and C++, where developers often need to allocate and free memory manually, `Python handles most memory-management operations internally`.

In CPython, memory management primarily involves two important mechanisms:

1. Reference Counting
2. Garbage Collection (GC)

**Reference Counting**

Reference counting is a `memory-management technique` in which Python tracks how many references point to a particular object.

When the reference count becomes zero, the object can be deallocated immediately in CPython.

```py
import sys

a = [10, 20, 30]
print(sys.getrefcount(a)) # Can get reference count of variable 'a'
```

Reference counting works well in most situations, but it has one **limitation**: `Circular References`.

```py
import gc

class Person:
    pass

a = Person()
b = Person()

a.friend = b # a have reference of 'b'
b.friend = a # b have reference of 'a
del a
del b

print(gc.collect()) # 2 - Python's cyclic garbage collector identifies the two unreachable objects while we called delelete above.

print(gc.collect()) # 0 - No unreachable objects found because 2 objects are already collected.
```

Their reference counts don't become zero. Therefore, reference counting alone cannot clean them up. This is where `Python's cyclic garbage collector` helps.

**Python's cyclic garbage collector** detects unreachable reference cycles and collects them.
BY `gc.collect()` - You can also manually trigger garbage collection:

---------

# Difference between threading.Lock, RLock, and Semaphore?

## threading.Lock (Basic Lock)

A Lock allows only `one thread at a time` to enter a critical section. Once a thread acquires the lock, other threads must wait until it is released.

But there is a **limitation** in Lock - If the same thread tries to acquire the same Lock again without releasing it, it will block itself.

## threading.RLock (Reentrant Lock)

RLock allows the same thread to `acquire the same lock multiple times` without blocking itself. However, it must release the lock the same number of times it acquired it before another thread can acquire it.

Use - Imagine a class where one method calls another method that also needs the same lock. Means nested calls.

```py
import threading
lock = threading.RLock() # R lock 

def task():
    with lock:
        print("First lock acquired")
        with lock:
            print("Second lock acquired")
        print("Second lock released")
    print("First lock released")

t1 = threading.Thread(target=task)
t1.start()
t1.join()
```

## threading.Semaphore

A Semaphore` allows a limited number of threads to access a shared resource simultaneously`.

Unlike Lock and RLock, which generally allow one thread at a time, Semaphore can allow multiple threads based on its counter.

Use - Imagine your application has a database connection pool with only 5 available connections.

```py
import threading
import time

semaphore = threading.Semaphore(2) # 2 means - 2 threads at same time can access shared resource

def task():
    with semaphore:
        print(threading.current_thread().name, "entered")
        time.sleep(2)
        print(threading.current_thread().name, "exited")

threads = []

# Created 4 thread that are running same function.
for i in range(5):
    t = threading.Thread(target=task)
    threads.append(t)
    t.start()

for t in threads:
    t.join()

# Created 5 threads but semaphore value is 2 means when thread 1 and 2 will access resource , thread 3, 4 will wait.
```

**Important** - Without Semaphore, multiple threads can access the database simultaneously. If 20 requests comes at a same time to access db, all 20 may attempt database access.

**Other real world example of semaphore**

Office printer - If there are 3 printers and 20 employees want to print, Then we will use semaphore(3) to enter 3 requests only at same time.

A semaphore can control this before the requests enter the resource-intensive section.

-----------------

# What is FastAPI?

FastAPI is a modern Python web framework used to build APIs (Application Programming Interfaces).

It helps us create HTTP endpoints that allow frontend applications or other services to communicate with Python backend applications.

```
pip install "fastapi[standard]"
```

```py
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Welcome to FastAPI"}
```

```
fastapi dev main.py

App will start on: http://127.0.0.1:8000
```

We can also open fast API requests GUI > `http://127.0.0.1:8000/docs` This is `Swagger UI`, automatically generated by FastAPI.

-------

# Authentication implementation in Python

"In Python FastAPI, I generally implement authentication using `JWT` (JSON Web Tokens).

The implementation involves the following steps:

1\. **Password Hashing:** During user registration, I use a password-hashing library like `pwdlib` with `Argon2` to hash the password before storing it in the database. We never store plain-text passwords.

2\. **Credential Verification:** During login, I retrieve the user from the database and use `pwdlib` to verify the submitted password against the stored password hash.

3\. **JWT Generation:** Once credentials are verified, I use the `PyJWT` library's method `jwt.encode()` to generate a `JWT access token`. The token contains user information, such as the user ID, and an expiration time.

4\. **Return Access Token:** The backend returns the access token to the frontend with the token type `Bearer`.

5\. **Token Verification:** For subsequent protected API requests, the frontend sends the token in the Authorization header. In FastAPI, I use `OAuth2PasswordBearer` to extract the bearer token and `jwt.decode()` to verify its signature and expiration.

6\. **Authorize Request:** If the token is valid, the API processes the request; otherwise, it returns an HTTP 401 Unauthorized response."

### **Important: Understand these three libraries**

| Library / Component    | Responsibility                                     |
| ---------------------- | -------------------------------------------------- |
| `pwdlib[argon2]`       | Hash and verify passwords                          |
| `PyJWT` (`jwt`)        | Generate and verify JWT tokens                     |
| `OAuth2PasswordBearer` | Extract bearer token from the Authorization header |

```
pip install "fastapi[standard]" pyjwt "pwdlib[argon2]"
```

### Full code 

```py

```
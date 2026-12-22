## What is __slots__ in Python?

Normally, `Python objects maintain an internal __dict__` to store their instance attributes. This consumes additional memory.

- __slots__ is a Python class feature used to optimize memory consumption.
- Prevents adding undeclared instance attributes.
- You cannot dynamically add new attributes unless they are declared in __slots__.

```py
class Employee:
    __slots__ = ("name", "age") # define attributes.

    def __init__(self, name, age):
        self.name = name
        self.age = age

emp = Employee("John", 30)
# You can not assign an attribute that not decleared with slot.
emp.department = "IT"  # AttributeError

# Without Slot you can assign that. meaning dynamically adding new attributes allowed.
```
-----

## What is the difference between shallow memory usage and deep memory usage when analyzing Python objects? How would you measure the actual memory consumed by a nested object?

### Shallow memory measurement

Python provides `sys.getsizeof()` to measure an object's direct memory usage in `bytes`. However, this does not include the memory occupied by nested objects.

### Deep memory measurement

To measure the complete memory footprint, including nested objects, we can use tools such as:
- `tracemalloc` — tracks memory allocations in Python.
- `Pympler` — provides asizeof() to estimate the complete size of nested objects.

```py
import sys

data = [10, 20, [30, 40]]

print(sys.getsizeof(data)) # 80 (not include the memory occupied by nested objects)

# Install pympler library first

from pympler import asizeof

data = [10, 20, [30, 40]]
print(asizeof.asizeof(data)) # 280 (includes the memory consumed by nested objects)
```

----------

## Suppose you have a Python application processing 10,000 records. Memory consumption keeps increasing even after processing is complete.

**How would you investigate and identify the cause of this memory growth?**

1. `Check references`: Identify whether objects are still referenced by lists, dictionaries, global variables, caches, or closures.
2. Use `tracemalloc`: Identify which parts of the application are allocating the most memory.
3. Use `Pympler`: Measure the memory footprint of large or nested objects.
4. `Check garbage collection`: Use **gc** to investigate unreachable objects and reference cycles.
5. `Release references`: Clear or delete large collections when they are no longer required.

```py
import tracemalloc

tracemalloc.start()

# Your data processing logic
records = [i for i in range(100000)]

snapshot = tracemalloc.take_snapshot()

for stat in snapshot.statistics("lineno")[:5]:
    print(stat)

del records
```

-----

## What is a memory leak caused by closures in Python?

Closures can keep variables from an outer function alive even after the outer function has completed.

A closure doesn't necessarily cause a memory leak.

It `becomes a potential memory leak when the closure remains reachable longer than necessary and holds references to large objects`.

```py
def create_processor():
    large_data = [i for i in range(1000000)]
    def process():
        return len(large_data)
    return process

processor = create_processor()
print(processor())  # 1000000
```

If we no longer need the closure: Use `del processor`.
---------

## What is the difference between multithreading, multiprocessing, and asynchronous programming

### 1. Multithreading

- Multiple threads execute within the same process.
- They share the process memory.
- Useful for I/O-bound tasks such as file operations, network requests, and database calls.
- In standard CPython, the GIL limits parallel execution of Python bytecode across threads.

### 2. Multiprocessing

- Creates multiple independent processes.
- Each process has its own memory space and Python interpreter.
- Useful for CPU-bound tasks such as heavy calculations, image processing, and computational workloads.
- Can achieve true parallel execution across CPU cores.

### 3. Asynchronous programming

- Uses an event loop to manage multiple concurrent tasks.
- When one task awaits I/O, the event loop can execute another ready task.
- Useful for handling multiple API calls, database operations, and network requests.
- Usually uses a single thread, although it can work with threads or processes too.

----------

## What is the difference between raise and raise from in Python?

`raise` is used to explicitly throw an exception.
```
raise ValueError("Division by zero is not allowed")
 ```

**raise from** is used for `exception chaining`. It allows us to raise a new exception while preserving the original exception that caused it.

```py
def get_user():
    try:
        user_id = int("ABC")
    except ValueError as e:
        raise RuntimeError("Unable to process user ID") from e
```
Here:
- Original exception: ValueError
- New exception: RuntimeError
- from e preserves the original cause.

Python will show both exceptions in the traceback.

**use case** - Imagine your AI application calls an external LLM API.

The API request fails because of a connection error. Instead of exposing a low-level connection error to the application, you can raise a meaningful application-level exception while preserving the original cause.

----------

## What is the difference between composition and inheritance in Python?

Inheritance represents an `IS-A relationship`, where a child class inherits functionality from a parent class. Composition represents a `HAS-A relationship`, where one class uses objects of other classes. 

**I generally prefer composition** - Instead of creating one large inheritance hierarchy, we can create independent classes and combine them using composition. This makes the application easier to maintain, test, and replace individual components.

```py
class Engine: # Parent class
    def start(self):
        print("Engine started")

class Car:
    def __init__(self):
        self.engine = Engine() # Composition way instead of Inheritance

    def start_car(self):
        self.engine.start()

car = Car()
car.start_car()
```

-------------

## Caching -  Python performance 

Explain the **difference between functools.lru_cache and functools.cache**. When would you use caching in an AI application?

Usecase: Suppose an API call takes 3 seconds. If the same request comes again, instead of calling the API again, we return the cached response.

### A. lru_cache

LRU stands for Least Recently Used. It stores function's result with configurable maximum cache size. When the cache becomes full, the least recently used entry is removed.

Memory Control is better in this because it has configurable max size to avoid unnessary caches.

```py
from functools import lru_cache

@lru_cache(maxsize=100)
def calculate(n):
    print("Calculating...")
    return n * n

print(calculate(5))  # Calculates
print(calculate(5))  # Returns cached result
```

### B. cache

It stores results without a maximum cache-size limit. It can grow indefinitely.

```py
from functools import cache

@cache
def calculate(n):
    print("Calculating...")
    return n * n

print(calculate(5))
print(calculate(5))
```

-------------

## What is the difference between in-memory caching and distributed caching?

`In-memory caching` stores data within the application's process memory, so it is fast but generally limited to a single application instance. 

`Distributed caching`, such as Redis, stores data in a separate service that multiple application instances can access. Redis also provides TTL, eviction policies, and configurable persistence. 

I would prefer Redis for production applications running across multiple servers because it provides centralized cache management and shared access.

-----------------

## Authentication and Authorization — Complete implementation flow

### Part 1: Authentication (Verify user identity)

1\. **Login request:** Frontend sends username and password to the FastAPI `/login` endpoint.

2\. **FastAPI receives request:** FastAPI catches the request using the POST route and validates the request body through a Pydantic model.

3\. **Extract credentials:** Use `OAuth2PasswordRequestForm` to extract the username and password from form dat, or simple Pydantic way to get data.

4\. **Verify credentials:** Check the username in the database and verify the submitted password against the stored hashed password using a library such as `pwdlib`.

5\. **Generate JWT token:** If credentials are valid, use the `PyJWT` library to generate a signed JWT containing claims such as user ID, role and expiration time.

6\. **Return token:** FastAPI returns the access token to the frontend.

### Part 2: Validate JWT on subsequent requests

7\. **Protected API request:** Frontend sends the JWT in the Authorization header as a Bearer token.

8\. **Extract token:** Use `OAuth2PasswordBearer` to extract the token from the Authorization header.

9\. **Dependency injection:** Use FastAPI's `Depends()` to execute a reusable authentication dependency before the protected endpoint.

10\. **Validate JWT:** Use `PyJWT` to decode and verify the token's signature, expiration and other required claims.

11\. **Identify user:** Extract the user ID from the validated token and retrieve the corresponding user from the database.

12\. **Authentication result:** If the token is invalid or expired, return HTTP 401. Otherwise, continue to authorization.

### Part 3: Authorization (Check user permissions)

13\. **Check user role:** Retrieve the user's role, such as Admin, Editor or Viewer.

14\. **Check permissions:** Verify whether the user's role has permission to perform the requested operation on the resource.

15\. **Grant or reject access:** If permission exists, allow the request. Otherwise, return HTTP 403 Forbidden.

16\. **Process request:** The FastAPI endpoint executes its business logic and returns the response.

## **Important libraries to remember**

| Library / Feature         | Purpose                           |
| ------------------------- | --------------------------------- |
| FastAPI                   | API endpoints                     |
| Pydantic                  | Request validation                |
| OAuth2PasswordBearer      | Extract Bearer token              |
| OAuth2PasswordRequestForm | Extract login credentials         |
| PyJWT                     | Generate and validate JWT         |
| pwdlib                    | Password hashing and verification |
| Depends()                 | Dependency injection              |
| RBAC                      | Authorization / role checking     |

---------
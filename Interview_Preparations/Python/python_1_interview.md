## Question 1. What is the difference between mutable and immutable data types in Python?

**Mutable**: An object whose contents can be modified after creation without creating a new object. Ex. List, Dict, Set

**Immutable**: An object whose contents cannot be modified after creation. Ex. Integer, Str, float etc.

### How to check whether two variables reference the same object?

Python provides the `id() function`.

```py
a = [1, 2, 3]
b = a

print(id(a)) #1694731100160
print(id(b)) #1694731100160

print(a is b) # True
```

## What is the difference between == and is in Python?

Operator	Purpose
==	        Checks whether two objects have equal values
is	        Checks whether two variables reference the same object

```py
a = [10, 20, 30]
b = [10, 20, 30]

print(a == b) # True
print(a is b) # False
```

## Shallow Copy and Deep Copy?

`Shallow Copy`: Creates a new outer object, but nested objects are still shared between the original and copied objects.

`Deep Copy`: Creates a new object and recursively copies nested objects as well.

```py
import copy # inbuilt module

a = [[1, 2], [3, 4]]
b = copy.copy(a) # Shallow Copy
b = copy.deepcopy(a) # Deep Copy
```

## What is the difference between List, Tuple, Set, and Dictionary in Python?

1. List: Correct. Ordered, mutable, allows duplicates.
2. Tuple: Correct. Ordered and immutable. But it's not necessarily fixed-size; its size simply cannot be changed after creation.
3. Set: Correct. Unordered, mutable, stores unique elements. Also useful for set operations like union and intersection.
4. Dictionary: Correct. Stores key-value pairs. However, keys don't have to be strings. They can be any hashable type, such as strings, integers, or tuples (if their elements are hashable).


## *args and **kwargs in Python?

`*args`: Accepts multiple positional arguments. *args collects positional arguments into a tuple.
`**kwargs`: Accepts multiple keyword arguments. **kwargs collects keyword arguments into a dictionary.

## difference between List Comprehension and Generator Expression?

`List Comprehension`: Creates the complete list in memory immediately.
`Generator Expression`: Generates values one at a time when requested instead of creating the complete collection immediately.

## Iterable and Iterator? 

1. `Iterable`: Any object that can be iterated over, such as a list, tuple, string, set, or dictionary.
2. `Iterator`: An object that returns one value at a time using next(). It is not a function.
3. `iter()`: Converts an iterable into an iterator. Yes, you can pass a dictionary too.
4. `next()`: Returns the next value from an iterator. When exhausted, it raises StopIteration (not StopException).

```py
my_list = [10, 20, 30] # Interable

iterator = iter(my_list) # Iterator
print(next(iterator))  # 10

data = {"a": 1, "b": 2}

iterator = iter(data)
print(next(iterator))  # a
# By default, iterating over a dictionary returns its keys.
```

## Generators?

A generator is a `special type of iterator` that generates values one at a time instead of storing all values in memory.

We create generators using: Generator functions with `yield`, Generator expressions.

`yield` - returns a value, pause execution, remember previous state and resume from the same position. 

```py
def generate_numbers(): # Generator functions
    yield 10
    yield 20

gen = (x * 2 for x in range(5)) # Generator expressions
```

**Why we use Generator**

`Generators are memory-efficient` because they generate values on demand (lazy evaluation), instead of creating and storing the entire collection in memory.

## Decorators in Python?

A decorator is a function that adds extra functionality to an existing function without modifying its original code. Decorators are commonly used for logging, authentication, authorization, performance monitoring, and caching.

```py
def my_decorator(func):
    def wrapper():
        print("Before function execution")
        func()
        print("After function execution")
    return wrapper

@my_decorator # custom decorator
def greet():
    print("Hello Python")

# It is equivalent to:
greet = my_decorator(greet)
```

## Lambda Function in Python?

Lambda functions don't require the `def` keyword or an explicit function name. These are shorter way to write a function is a single expression.

```py
add = lambda a, b: a + b
```
## Different Variables?

`Local variable`: A variable created inside a function. It can only be accessed within that function.
`Global variable`: A variable declared outside functions. It can be updated using `global` keyword inside a function.
`Nonlocal variable`: Used inside nested functions to modify a variable belonging to the nearest enclosing function.

## What is the LEGB rule in Python?

LEGB `defines the order` in which Python searches for a variable.

LEGB stands for:
- L – Local: Inside the current function.
- E – Enclosing: Inside the outer function.
- G – Global: At module level.
- B – Built-in: Python's predefined names.

## difference between __init__() and __new__()?

__new__() creates and returns a new object.  
__init__() It does not return anything. It initializes the object's attributes after creation.

```py
class Employee:
    def __new__(cls, name):
        print("Creating object")
        return super().__new__(cls)

    def __init__(self, name):
        print("Initializing object")
        self.name = name

emp = Employee("John")
```

## Inheritance in Python?

Inheritance is an OOP concept where one class can reuse properties and methods of another class. 

**Types of Inheritence** - Python supports single, multiple, multilevel, hierarchical, and hybrid inheritance.

```py
# Multiple Inheritance, Main inherited two classes.
class Main(ChildA, ChildB):
    pass

# Multilevel inheritance - C inhertied B and D inherited C.
class C(B):
class D(C):

# Hierarchical inheritance, Same Class inherited by multiple child classes.
class Dog(Animal):
class Cat(Animal):

# Hybrid inheritance
# Combination of two or more inheritance types.
```

## What are Instance method, Class method and static method?

1. Instance Method: `Takes self as the first parameter` and can access instance variables and class variables.
2. Class Method: Uses `@classmethod and takes cls as the first parameter`. It can access and modify class-level data. It can be called using the class or an instance.
3. Static Method: `Uses @staticmethod`. It doesn't take self or cls. Used for utility methods logically related to the class.

## How can a child class override a method of its parent class? Can you explain with an example?

**Method Overriding**

When a child class defines a method with the same name as a method in its parent class, it overrides the parent's implementation.

`You don't need abstraction or super() to perform overriding.`

**What is super() used for?**

super() allows you to call the parent class implementation from the child class.

```py
class Child(Parent):
    def show(self):
        super().show() # parent also have same method name show()
        print("Child method")
```

## What is MRO (Method Resolution Order) in Python?

MRO `defines the order` in which Python searches for methods and attributes in an inheritance hierarchy.

```py
# Both class A and B have same method name show()

class A:
    def show(self):
        print("Class A")

class B:
    def show(self):
        print("Class B")

class C(A, B): # Multiple inheritance
    pass

obj = C()
obj.show() # output - Class A
```

Python searches according to the inheritance order. Here, C inherits from A first and then B.

So the search order is: `C → A → B → object`

**How to check MRO?**

```py
print(C.mro()) OR print(C.__mro__)

[<class '__main__.C'>, <class '__main__.A'>, <class '__main__.B'>, <class 'object'>]
```

## What is GIL?

GIL stands for Global Interpreter Lock.

In traditional CPython builds, GIL is a mechanism that `allows only one thread at a time` to execute Python bytecode within a process.

**Why does Python have GIL?**

Historically, GIL simplifies memory management and protects CPython's internal object structures, including reference counting.

### If GIL allows only one thread at a time, why do we need multithreading?**

There are two major types of tasks:

**- CPU-bound:** Tasks that require heavy CPU computation, such as image processing, mathematical calculations, etc.

**- I/O-bound:** Tasks that spend time waiting for external operations, such as API calls, database queries, file downloads, etc.

**What happens when we have 2 threads**

1. Thread `A acquires GIL` and starts executing Python code.
2. Thread A sends the API request.
3. While waiting for the network response, Thread `A releases GIL`.
4. Thread `B acquires GIL` and starts executing.
5. Thread B also sends its API request.
6. Both requests are now waiting for their respective responses `concurrently`.
7. When responses arrive, the threads get opportunities to execute Python code again.

**Important -**

- Multithreading allows multiple threads to make progress concurrently.
- GIL controls execution of Python bytecode. 

`Multithreading doesn't mean multiple processes`, In multithreading, we create multiple threads inside one process.

```
- Process = Python application.
- Thread A = API call 1.
- Thread B = API call 2.

Both threads share the same process memory.
```

### Lets understand diff between Concurrency vs Parallelism

This is the most important distinction.

| Concurrency                                              | Parallelism                                      |
| -------------------------------------------------------- | ------------------------------------------------ |
| Multiple tasks make progress during overlapping periods. ex. Two apis are waiting for data. | Multiple tasks execute at exactly the same time. |
| Tasks can take turns executing.                          | Tasks execute simultaneously.                    |
| Can happen on a single CPU core.                         | Requires multiple execution resources.           |


### If I have a CPU with 4 cores and run 4 Python threads performing heavy mathematical calculations, will all four threads execute Python bytecode simultaneously in traditional GIL-enabled CPython?

- Even with 4 CPU cores, traditional GIL-enabled CPython allows only one thread at a time to execute Python bytecode within a process.
- Threads take turns acquiring the GIL.
- This is concurrency, not parallel execution.
- For CPU-bound parallel execution, multiprocessing is generally preferred.

## How to implement multiprocessing?

Python supports multiprocessing through its built-in `multiprocessing` module.

The main `purpose is to achieve true parallel execution` using multiple processes and CPU cores, particularly for CPU-intensive tasks.

```py
from multiprocessing import Process
import os

def calculate(name):
    print(f"Process {name}, PID: {os.getpid()}") # getpid - Returns the current process ID

if __name__ == "__main__":

    p1 = Process(target=calculate, args=("A",)) # Creates a new process
    p2 = Process(target=calculate, args=("B",))

    p1.start()
    p2.start()

    p1.join()
    p2.join()

    print("Both processes completed")
```

In Above code - Separate processes can execute Python code in parallel on different CPU cores.

### Another useful approach: ProcessPoolExecutor

In real-world applications, you will often see this approach:

```py
from concurrent.futures import ProcessPoolExecutor

def calculate(n):
    return n * n

if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=4) as executor: # creates a pool of up to four worker processes.
        results = executor.map(calculate, [1, 2, 3, 4, 5]) # distributes tasks among available workers.

        print(list(results))
```

## If multiprocessing provides true parallelism, why not use it everywhere instead of multithreading?

The answer is: `Multiprocessing comes with additional overhead`, and `parallelism is not always beneficial`.

Let's understand three reasons.

**1. Process creation overhead**

Every process has:

- Its own Python interpreter.
- Its own memory space.
- Its own GIL (in traditional CPython).
- Creating and managing multiple processes consumes resources.

For example, if you need to execute 100 simple API calls, creating 100 separate processes would be unnecessarily expensive.

**2. Memory consumption**

Suppose you have 4 processes.

Each process has its own memory space. Unlike threads, processes don't automatically share application memory.

This can increase memory consumption and require additional communication mechanisms.

**3. API calls are I/O-bound**

Consider downloading 100 files.

When a process sends an API request, it spends most of its time waiting for the network response.

During this waiting period, CPU resources are not doing much work.

Using multiprocessing to create separate processes for these API calls adds unnecessary overhead.

Multithreading or asyncio can handle this much more efficiently.

### **Comparison**

| Scenario                        | Preferred approach  |
| ------------------------------- | ------------------- |
| 100 API calls                   | Asyncio             |
| Multiple file downloads         | Asyncio / Threading |
| Database I/O operations         | Asyncio / Threading |
| Heavy mathematical calculations | Multiprocessing     |
| Image processing                | Multiprocessing     |
| CPU-intensive data processing   | Multiprocessing     |


## Suppose you have 100 API calls. Would you prefer Multithreading or Asyncio, and what is the fundamental difference between them?

For 100 API calls, I would generally prefer asyncio, assuming the API calls are I/O-bound and the HTTP library supports asynchronous requests.

Creating and managing 100 threads introduces additional overhead.

Multithreading doesn't necessarily mean creating 100 threads. We **can use a thread pool**, for example, with 10 or 20 worker threads to handle 100 API calls.

### What is meaning of worker thread and thread pool, How can we implement that?

A worker thread is simply a thread that performs tasks assigned to it by a thread pool.

Instead of creating 100 separate threads for 100 API calls, we can `create a fixed number of worker threads, say 10`. Those 10 threads can process the 100 tasks in batches.

**Python provides ThreadPoolExecutor for this:**

ThreadPoolExecutor is Python's built-in utility to manage that pool.

```py
from concurrent.futures import ThreadPoolExecutor
import requests

def call_api(url):
    response = requests.get(url)
    return response.status_code

urls = ["https://example.com"] * 100

with ThreadPoolExecutor(max_workers=10) as executor: # maximum of 10 worker threads.
    results = list(executor.map(call_api, urls)) # executor.map - distributes the 100 tasks among those workers.
```

### We can call APIs request with in thread as well. Does multithreading support asynchronous programming?

Technically, multithreading can be used to achieve asynchronous behaviour **from the application's perspective**. 

We can call api request inside a thread, and main thread can continue doing other work. However, the API call inside that worker thread is still synchronous/blocking from that **worker thread's perspective**.

**How is asyncio different?**

With asyncio, we don't need a separate OS thread for each task.
- The event loop starts an asynchronous API request.
- When the request reaches an await that suspends execution, the event loop can run another task.
- Once the response arrives, the suspended task resumes.

-------------------

## Lets understand concept of async and non-blocking

```py
async def call_api():
    response = requests.get("https://example.com")
    return response.status_code
```

call_api() is declared with async but `requests.get() is a synchronous`, blocking operation.

While the API request is waiting for a response, `it blocks the event loop`. Therefore, another_task() cannot make progress during that time. Why blocked the event loop becasuse requests.get is not asynchronous operation.

**Note** - `Just writing async does not automatically make a function non-blocking`.

### How can we acheieve pure asynchronous with async and reqest.get or any blocking operartion?

Solution: **asyncio.to_thread()**

- `asyncio` manages asynchronous tasks using an event loop.
- `to_thread()` moves a blocking synchronous function to a worker thread.
- `await` lets the async task suspend until the worker thread returns its result, while the event loop remains free to run other tasks.

```py
import asyncio
import requests

def call_api():
    response = requests.get("https://example.com")
    return response.status_code

async def another_task():
    await asyncio.sleep(1)
    print("Another task completed")

async def main():
    result = await asyncio.gather(
        asyncio.to_thread(call_api),
        another_task()
    )

    print(result)

asyncio.run(main())
```

**One thing to notice -**

We cannot put `await before requests.get()` because requests.get() is a synchronous function, not an awaitable coroutine.

```py
async def api_a():
    response = await requests.get(url)  # Incorrect
```

This raises a TypeError because `requests.get() returns a normal Response object, not an awaitable object`. And `await works with awaitable objects, not ordinary synchronous function calls`.

**Correct way**

```py
async def api_a():
    response = await asyncio.to_thread( # to_thread() returns an awaitable coroutine.
        requests.get, url
    )
    return response.json()
```

**Using an asynchronous HTTP library** - Instead of requests, `we can use httpx libraray`. 

pip install httpx

```py
async def api_a():
    async with httpx.AsyncClient() as client:
        response = await client.get(url) # client.get() supports asynchronous execution, so we can directly use await.
        return response.json()
```

## What is difference between async def and normal def?

When we put async before def that becomes a **coroutine function**. A coroutine function is simply an async def function that can pause its execution and resume later.

While def are normal functions that executes immediately when called & return the result.

```py
# Normal function -  Executes immediately when called.
def greet():
    print("Hello")
result = greet()

# Coroutine function - Calling it does not execute its body immediately. It returns a coroutine object. It executes when awaited or scheduled as a task.
async def greet():
    print("Hello")

result = greet() # <sys>:0: RuntimeWarning: coroutine 'greet' was never awaited

# Lets use await now - 

# await result - You can not directly write like this. It will give compile error. "await" allowed only within async function.

async def main():
    await greet()

asyncio.run(main())
```

## How can we schedule a task without using await keyword?

Solution - using create_task

```py
async def main():
    task = asyncio.create_task(greet())
    await task

asyncio.run(main())
```

## Understand create_task()

- `await`: Waits for a coroutine to complete.
- `asyncio.create_task()`: Schedules a coroutine to run concurrently in the event loop.

**Using await directly**

```py
async def main():
    await task_a() # assume it takes 3 seconds
    await task_b() # it takes 2 seconds
    await task_c() # it takes 1 second
```

Total approximately 6 seconds. Each task completes before the next starts.

**Using create_task()**

```py
async def main():
    task1 = asyncio.create_task(task_a())
    task2 = asyncio.create_task(task_b())
    task3 = asyncio.create_task(task_c())

    result1 = await task1
    result2 = await task2
    result3 = await task3
```
Total approximately 3 seconds, assuming all tasks are I/O-bound. `All three tasks are scheduled before we await their results. They can therefore make progress concurrently.` create_task() separates task scheduling from waiting for its result 

-------

## What is the difference between asyncio.gather() and asyncio.wait() in Python?

`asyncio.gather()` - It runs multiple awaitables concurrently and waits for all of them to complete.
`asyncio.wait()` - It gives you more control over when to stop waiting. For example, suppose you start three tasks but want to continue as soon as the first task completes

```py
async def main():
    tasks = {
        asyncio.create_task(task("A", 3)),
        asyncio.create_task(task("B", 2)),
        asyncio.create_task(task("C", 1))
    }

    done, pending = await asyncio.wait(
        tasks,
        return_when=asyncio.FIRST_COMPLETED # ALL_COMPLETED, FIRST_EXCEPTION
    )

    print("Completed:", [t.result() for t in done]) # you can get done task 
    print("Still running:", len(pending)) 

    for t in pending: # If You need to cancel other running request, you can cancel as well.
        t.cancel()

asyncio.run(main())
```

### Role of create_task in asyncio.wait

asyncio.create_task() is not mandatory when using asyncio.gather(). But create_task must with asyncio.wait(). Unlike gather(), asyncio.wait() does not accept raw coroutine objects.

```py
# You'll get a TypeError in modern Python versions. because it requires task instead coroutine object.

await asyncio.wait([
    task("A", 3)
    task("B", 2)
])
```
----------

## what exactly is CPython?

CPython is:
- A software application/runtime.
- Primarily written in C.
- Responsible for compiling Python source code into bytecode and executing that bytecode.
- It includes a compiler and a virtual machine (interpreter).

It is a complete implementation of the Python language. When you install standard Python from python.org, you generally install CPython.

Think about JavaScript:
- JavaScript is the language.
- V8 is an implementation/engine that executes JavaScript.
- Chrome uses V8 to run JavaScript.

### Which compiler does Python use?

Python commonly uses CPython, which is the standard implementation of Python. `CPython has an internal compiler` that compiles Python source code into bytecode, and its Python Virtual Machine (PVM) executes that bytecode. `The compiler is an internal component of CPython (CPython's internal compiler is generally referred to as the CPython compiler), not a separate application that I need to install`. 

------

## Lets see how Compiler and Interpreter works in JavaScript?

JavaScript also uses a combination of **compiler and interpreter**, and both are part of the V8 engine in Chrome and Node.js.

### V8 engine components

V8 uses two important execution components:

1. **Ignition** – V8's interpreter. It executes JavaScript bytecode.
2. **TurboFan** – V8's optimizing compiler. It compiles frequently executed code into optimized machine code.

[V8 JavaScript engine Architecture Diagram (Click to see)](https://images.openai.com/static-rsc-4/A_0-dvSGj7I-of9ctSJfFpqm0xMdswNXfIt56rAZujORz6fuQCiTDqcM-AnanuG4IGYxHDcMlw-H4yZYnZYQuncLy-VhF-ZU6FPbZ09PkqfgykUT4lDkSoxVimX3GYBosg5xFNPVbBhMS4OJzQ69Q8k0gPQXLrZiSRcHiqXfFeI?purpose=inline)

### How JavaScript executes in V8?

The simplified flow is:

1. JavaScript source code is parsed.
2. V8 generates bytecode.
3. Ignition interprets and executes the bytecode.
4. TurboFan can optimize frequently executed code by compiling it into machine code.

This is called **Just-In-Time (JIT) compilation**.

-------------
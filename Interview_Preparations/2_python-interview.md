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

## What is the difference between List and Tuple in Python?

`List`: Mutable collection. We can add, remove, or modify elements. Used for Dynamic data. Syntax: []
`Tuple`: Immutable collection. Once created, its elements cannot be reassigned. Used for Fixed collection. Syntax: ()

## *args and **kwargs in Python?

`*args`: Accepts multiple positional arguments. *args collects positional arguments into a tuple.
`**kwargs`: Accepts multiple keyword arguments. **kwargs collects keyword arguments into a dictionary.

## difference between List Comprehension and Generator Expression?

`List Comprehension`: Creates the complete list in memory immediately.
`Generator Expression`: Generates values one at a time when requested instead of creating the complete collection immediately.

## Iterable and Iterator? 

`Iterable`: An object that you can loop over, such as a list, tuple, string, or dictionary.
`Iterator`: An object that remembers its current position and returns elements one at a time using `next()`.

## Generators?

A generator is a `special type of iterator` that generates values one at a time instead of storing all values in memory.

We create generators using: Generator functions with `yield`, Generator expressions.

`yield` - returns a value, pause execution, remember previous state and resume from the same position. 

```py
def generate_numbers():
    yield 10
    yield 20
```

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

Inheritance is an OOP concept where one class can reuse properties and methods of another class. Python supports single, multiple, multilevel, hierarchical, and hybrid inheritance.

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
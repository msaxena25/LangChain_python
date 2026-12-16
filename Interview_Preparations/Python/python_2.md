## What is FastAPI, and how is it different from Flask and Django?

FastAPI is a modern, high-performance Python web framework used to build REST APIs and backend services.

Its important features are:

- `Automatic Swagger documentation`: Generates interactive API documentation.
- `Data validation`: Uses Python type hints and Pydantic.
- `Asynchronous support`: Supports async and await.
- `High performance`: Built on Starlette and Pydantic.
- `Dependency injection`: Provides a built-in dependency management mechanism.

### FastAPI vs Flask vs Django

**FastAPI** - FastAPI web framework is more focused on API development. Supports async programming, automatic validation and Swagger documentation.

**Flask** - Lightweight Python web framework. Gives developers flexibility to choose their own libraries and architecture. Additional extensions are commonly used for validation and API documentation.

**Django** - Full-stack web framework. Provides built-in ORM, authentication, admin panel, database management and many other features.

----------

## How does a request travel from the frontend to the FastAPI backend, and how does FastAPI process and return the response?

**First, understand how we define an API**

```py
from fastapi import FastAPI

app = FastAPI() # Creates the FastAPI application instance.

@app.get("/employees") # Registers a GET endpoint.
def get_employees():
    return [
        {"id": 1, "name": "John"},
        {"id": 2, "name": "David"}
    ]

# Other endpoints - 
@app.post("/employees")
@app.put("/employees/{id}")
@app.patch("/employees/{id}")
@app.delete("/employees/{id}")
```

**Lifecycle** - 

1. Frontend trigger request.Ex- GET /employees
2. Uvicorn (ASGI Server) - It receives HTTP requests and communicates with the FastAPI application.
3. FastAPI Application or Fast API Routing - Matches HTTP method and URL to the registered route.
4. Endpoint function: Executes your Python code and returns the response.
5. Response: FastAPI serializes the returned Python data into JSON and sends an HTTP response.

### What happens when we send a POST request?

When Frontend call POST request and send data into body like below - 

```js
body: JSON.stringify({
        name: "John",
        age: 30
    })
```

**Fast API EndPoint -**

```py
from pydantic import BaseModel

class Employee(BaseModel):
    name: str
    age: int

@app.post("/employees")
def create_employee(employee: Employee): # Create Pydantic Model and pass here to Validate fields coming from Frontend.
    return {
        "message": "Employee created",
        "employee": employee
    }
```

Here is what FastAPI does:

1. `Receives` the POST request.
2. `Reads` the JSON request body.
3. Uses Pydantic to `validate the data` against the Employee model.
4. If valid, passes the validated object to create_employee().
5. Executes the function and `returns JSON`.
6. If invalid, FastAPI `automatically returns a validation error` (normally HTTP 422).

**This automatic validation is one of FastAPI's major advantages.**

----------

## FastAPI supports both synchronous and asynchronous endpoint functions ?

```py
@app.get("/employees")
def get_employees():
    return {"message": "Sync endpoint"}

@app.get("/products")
async def get_products(): # FastAPI runs the coroutine through the asynchronous event loop.
    return {"message": "Async endpoint"}
```

FastAPI asynchronous - This is particularly important when integrating FastAPI with database clients and external APIs.

----------

## What is Pydantic in FastAPI, and why do we use Pydantic models instead of simply accepting a normal Python dictionary as request data?

1. Pydantic models define the expected schema.
2. They specify required fields, Optional Fields and their data types, Minimum/maximum values, String length and patterns etc.
3. FastAPI uses Pydantic to validate incoming request data.
4. Invalid data automatically generates a validation error.

**FastAPI doesn't necessarily crash if validation fails.**

It normally returns an HTTP `422 Unprocessable Entity` response with validation details.

**Pydantic also supports serialization.**

It helps convert and structure Python objects into data suitable for JSON responses.

## Is Pydantic mandatory for POST api?

No, Pydantic is not mandatory for a FastAPI POST API. You can directly accept a `dictionary`.

```py
@app.post("/employees")
def create_employee(data: dict): # Simple Dictonary
    return {
        "message": "Employee created",
        "employee": data
    }
```
FastAPI automatically converts the incoming JSON object into a Python dictionary and passes it to data.

Pydantic is not mandatory in FastAPI. We can directly accept a dictionary in a POST endpoint, and FastAPI converts the incoming JSON body into a Python dictionary. However, using a Pydantic model is recommended when we need structured data, automatic type validation, required-field validation, and better error handling.

------------

## What is Dependency Injection in FastAPI, and why do we use `Depends()`?

Dependency Injection is a `design pattern` in which a function or class receives its required dependencies from an external source rather than creating them internally. External Sources like objects, functions, services, database connections, authentication logic, etc.

FastAPI provides `Depends()` to implement dependency injection.

```py
from fastapi import FastAPI, Depends # We import Depends here.
app = FastAPI()

def get_token():
    return "my-secret-token"

@app.get("/profile")
def get_profile(token: str = Depends(get_token)):
    return {"token": token}
```

**How it works?**

1. FastAPI sees Depends and assigned dependency. Like Depends(get_token).
2. FastAPI calls that dependency function. Ex -  get_token()
3. It gets the returned value.
4. It injects that value into the token parameter.
5. Your endpoint uses that value.

**Usecases** - Database session management, Authentication and authorization, Reusable service classes, Common request-level logic.

---------

## How would you use Dependency Injection in FastAPI to manage database connection and avoid duplicating the connection logic?

First we create a separate database dependency. (In separate file as well)

```py
def get_db():
    db = SessionLocal()
    try:
        yield db # provides that session to the endpoint.
    finally:
        db.close()
```

**Inject it into same endpoints / request**

```py
@app.get("/dashboard")
def dashboard(
    db1 = Depends(get_db), # get_db() executes once and receives the session.
    db2 = Depends(get_db) # db2 - this also receive same session.
):
    return {"message": "Dashboard"}
```

**Inject it into multiple endpoints**

```py
@app.get("/users")
def get_users(db = Depends(get_db)): # executes once and receives the session.
    return db.query(User).all()


@app.get("/employees")
def get_employees(db = Depends(get_db)): # executes once and receives separate session.
    return db.query(Employee).all()
```

**How Instance are working?**

Like Angular, Here we dont have any Dependency Injector. FastAPI has `dependency caching` enabled by default (`use_cache=True`).

- `Within the same request`, if the same dependency is requested multiple times, FastAPI normally reuses its result.
- `Across separate requests`, it normally calls the dependency again.
- It does not automatically maintain one global database session for all users or access application.

### Follow up Question - What does yield actually do?

There are three important steps:

1. SessionLocal() creates a database session.
2. yield db provides that session to FastAPI and `pauses the function`.
3. After the request's dependency lifecycle finishes, FastAPI `resumes the function` and executes finally, closing the session.

**Think of yield as**: Give the session to the endpoint, pause here, and continue cleanup / closing later.

**What happens if we use return instead?**

```py
def get_db():
    db = SessionLocal()
    return db
```
This also returns one database session. It does not return all available connections. But there is a problem: there is no cleanup code after the return. You would need another mechanism to close the session.

--------

## How we handle maximum database Connections?

This is a separate concept called **Connection Pooling**.

Suppose your database connection pool has a maximum of 10 connections.

- When a request needs a database connection, the pool provides one.
- When the session is closed, its connection can be returned to the pool.
- If all connections are occupied, another request may have to wait or eventually receive a timeout/error.

----

## What is the difference between async def and def endpoints in FastAPI, and when should we use each?

**How FastAPI handles def**

When a request arrives, FastAPI executes a `normal def` endpoint in an external thread pool.

It doesn't execute directly on the event loop thread.

This is useful for synchronous operations and blocking libraries.

**How FastAPI handles async def**

FastAPI executes an `async def` endpoint on the event loop. When execution reaches await, the coroutine suspends while waiting for the asynchronous operation. The event loop can execute other tasks in the meantime.

--------------

## What is the difference between ASGI and WSGI, and why does FastAPI use ASGI?

`WSGI and ASGI are interfaces` between Python web servers and Python web framework like FAST API.

### WSGI – Web Server Gateway Interface

WSGI is the `traditional synchronous interface`.

For example, suppose your **Flask application** receives three API requests.

- Request 1 starts processing.
- If it performs a blocking operation, its worker remains occupied.
- Other requests need other available workers to make progress.

Traditional WSGI applications handle requests synchronously, typically using multiple worker processes or threads for concurrency.

[WSGI Flow diagrm](https://images.openai.com/static-rsc-4/ANbbABgbyywneZ-oaMHQUiQz9lYmcD9iO4CuiHSzQxGpjcPQtMzgRstozxH5r3NvrCc4wbMu_NHtyA0eRN5mQn6Pypb90viXTMfYbNqS-SpfuTLNGOKcCs7VAtFv_3v11q_zis3e5mGnc_QH2YN0sVQiT0D-MZmeuXo6cJDHSLM?purpose=inline)

Web server - **Gunicorn, uWSGI**

Framework examples:

- Flask (traditionally WSGI)
- Django (supports WSGI)

### ASGI – Asynchronous Server Gateway Interface

`ASGI is a newer interface` that supports both `synchronous` and `asynchronous` applications.

It supports:

- Async HTTP requests.
- WebSockets.
- Long-lived connections.
- Asynchronous request handling.

For example, suppose your FastAPI application receives three API requests.

If all three perform asynchronous HTTP calls, the event loop can switch between them while they wait for network responses.

[FastAPI Event Loop Diagram with ASGI](https://images.openai.com/static-rsc-4/P1s-g9OoUz-HcBUlByKoyddnvvL1lTLvV_xGU_Aykfw6wcH9rTW1hE3urZxCID5Rk0XYxk2OiqpD6-uat2spOXv37M_Z4DjAcP7rrjbkwQnjxzLLewypZTzQikTmvHzNU91Fmv241kI-4Z6shLXmWia4GY7OQ0lDMTCZnAKQP2Y?purpose=inline)

Web server - **Uvicorn, Daphne**

Framework examples:

- FastAPI
- Django (also supports ASGI)


## How does FastAPI use ASGI?

Let's understand the architecture:

Frontend send request.  
Uvicorn - ASGI server – receives HTTP requests  
FastAPI - ASGI-compatible web framework handle that request.

For example, when you run:

```bash
uvicorn main:app --reload
```

Uvicorn starts the ASGI server and serves your FastAPI application.

---------

## What is middleware in FastAPI, and why do we use it?

Middleware is a layer that `executes before and after` a request reaches the API endpoint. Think of middleware as a security checkpoint between the frontend and your FastAPI application.

## Why do we use middleware?

Common use cases:

| Use case               | Purpose                               |
| ---------------------- | ------------------------------------- |
| Logging                | Track incoming API requests           |
| Authentication         | Check credentials or tokens           |
| Performance monitoring | Calculate API response time           |
| CORS                   | Control cross-origin browser requests |
| Headers                | Add common response headers           |

One clarification: authentication can also be implemented using FastAPI's dependency injection. Middleware is not mandatory for authentication.

## How to create middleware in FastAPI?

FastAPI provides a simple `@app.middleware("http")` decorator. It works for both HTTP and HTTPS requests.

```py
from fastapi import FastAPI, Request
import time

app = FastAPI()

@app.middleware("http") # FastAPI's built-in decorator for registering HTTP middleware
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request) # Request processing before endpoint
    process_time = time.time() - start_time # Response processing after endpoint

    response.headers["X-Process-Time"] = str(process_time) # Append Total process with Response Header.

    return response
```

Let's understand the important parts:

- `request`: Contains incoming request information.
- `call_next(request)`: Passes the request to the next middleware or endpoint and waits for the response.
- After `await call_next(request)`, we can modify the response.

-----------------

## What is CORS, why do we need it in FastAPI, and how do we configure CORS with FAST API?


**CORS (Cross-Origin Resource Sharing)** is a browser security mechanism that controls whether a frontend application running on one origin can access resources from another origin.

Let's understand with an example.

Suppose:

- Your Angular frontend runs at `http://localhost:4200`.
- Your FastAPI backend runs at `http://localhost:8000`.

> The browser may block frontend JavaScript from accessing the backend response unless the backend allows that origin through CORS headers.

### How do we configure CORS in FastAPI

FastAPI provides `CORSMiddleware` in package `fastapi.middleware.cors`.

```py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"], # Which frontend origins are allowed
    allow_credentials=True, # Allow credentials such as cookies 
    allow_methods=["*"],
    allow_headers=["*"]
)
```

NOTE -  some cross-origin requests trigger a `preflight request` (`OPTIONS`) before the actual request. `CORSMiddleware` handles this.

----------

## What is the difference between CORS and authentication? Does enabling CORS mean our API is secure?

CORS and authentication serve different purposes. CORS controls which browser origins are allowed to access backend resources, whereas authentication verifies the identity of the user. Enabling CORS doesn't secure an API. We still need authentication and authorization mechanisms.

----------------

## What is JWT authentication, and how does it work in a FastAPI application?

JWT stands for **JSON Web Token**.

It is a token-based authentication mechanism used to securely transmit information about an authenticated user between a client and a server.

## How does JWT authentication work?

Suppose a user logs in to your application.

**1. Angular frontend** Sends username and password

**2. FastAPI backend** Validates user credentials

**3. JWT token generated** Backend signs and returns the token

**4. Frontend stores the token** Sends it with subsequent API requests

**5. FastAPI validates JWT** Checks signature and expiration

**6. Protected API executes**

A JWT has three parts separated by dots:

```
xxxxx.yyyyy.zzzzz
```

| Part      | Meaning                     |
| --------- | --------------------------- |
| Header    | Algorithm and token type    |
| Payload   | User information and claims |
| Signature | Verifies token authenticity |

For example, the payload might contain:

```
{
  "sub": "user123",
  "role": "admin",
  "exp": 1799999999
}
```

**Important:** JWT payload is encoded, not encrypted by default. Don't store passwords or sensitive information inside it.

## 4. How do we implement JWT in FastAPI?

FastAPI provides security utilities such as `OAuth2PasswordBearer`. We `can use a JWT library` to generate and verify tokens.

A simplified example:

```py
from fastapi import FastAPI, Depends
from fastapi.security import OAuth2PasswordBearer

app = FastAPI()

@app.post("/login")                 # Actually creates the login endpoint.
def login():
    # Validate username and password
    # Generate JWT token
    return {"access_token": "generated-jwt-token",
            "token_type": "bearer"}

oauth2_scheme = OAuth2PasswordBearer( # Declares the token URL for the OAuth2 password flow and extracts bearer tokens from requests.
    tokenUrl="login"
)

@app.get("/profile")
def get_profile(token: str = Depends(oauth2_scheme)):
    return {"message": "Protected profile"}
```

Here:

- `OAuth2PasswordBearer` extracts the bearer token from the request's Authorization header.
- `Depends()` injects the token into the endpoint.
- You still need to verify the JWT's signature, expiration, and relevant claims before trusting it.

------

## What is the difference between BackgroundTasks and asyncio.create_task() in FastAPI?

### BackgroundTasks in FastAPI

FastAPI provides a built-in feature called `BackgroundTasks`.

Suppose a user submits a registration form. You need to:
1. Save user information in the database.
2. Send a welcome email.

You don't want the user to wait until the email is sent. You can use BackgroundTasks. 

```py
from fastapi import FastAPI, BackgroundTasks

app = FastAPI()

def send_email(email: str):
    print(f"Sending email to {email}")

@app.post("/register")
def register(email: str, background_tasks: BackgroundTasks):
    # Save user in database

    background_tasks.add_task(send_email, email) # FastAPI executes the background task after sending the response.

    return {"message": "Registration successful"}
```

**asyncio.create_task()**

This is a Python asyncio feature, not specifically a FastAPI feature. It schedules a coroutine to run independently on the event loop.

-------------

## Can we use BackgroundTask to send email to 1000 Users for some offers or updates?

Instead of relying on in-process background tasks, consider a task queue such as:
- Celery
- RQ
- Dramatiq

These can use separate worker processes and a message broker such as Redis.

They provide better support for retries, monitoring, and distributed processing.

--------------

## What is the difference between PUT and PATCH HTTP methods in FastAPI?

- `PUT`: Used to replace the complete resource (record) with the provided representation.
- `PATCH`: Used to partially update a resource, such as changing only one field.

-------------

## What is the difference between HTTPException and a normal Python exception in FastAPI?

**Normal Python exception**

These are exceptions raised by Python when something goes wrong during execution.

Examples:
- TypeError
- ValueError
- ZeroDivisionError
- KeyError

```py
@app.get("/users/{user_id}")
def get_user(user_id: int):
    result = 10 / 0
    return {"result": result} # Here Python raises ZeroDivisionError.
```

Here Python raises `ZeroDivisionError`. If we don't handle it, FastAPI generally returns HTTP 500 (Internal Server Error). We can use `try-except` or create custom exception handlers.

**HTTPException in FastAPI**

FastAPI provides `HTTPException` when we intentionally want to return a specific HTTP error response.

Example:

```py
from fastapi import FastAPI, HTTPException

app = FastAPI()

@app.get("/users/{user_id}")
def get_user(user_id: int):
    user = None
    if user is None:
        raise HTTPException(  # Raising HTTPException ourself
            status_code=404,
            detail="User not found"
        )

    return user
```

404 means Not Found. FastAPI converts the exception into an HTTP response.

----------

## What is the difference between Pydantic request models and response models in FastAPI? How do we use response_model?

### 1. Request model

A request model defines the structure of data that the frontend sends to FastAPI.

We create a Pydantic model and FastAPI validates the incoming request against that defined Pydantic Model.

## 2. Response model

Now suppose your database contains the following employee information:  

```json
{
    "id": 101,
    "name": "John",
    "age": 30,
    "email": "john@gmail.com",
    "password": "secret123"
}
```

**You don't want to expose the password to the frontend.**

So you `create a separate response model`:

```py
# Define Response model
class EmployeeResponse(BaseModel):
    id: int
    name: str
    age: int
    email: str

# Then use `response_model`:

@app.get(
    "/employees/{employee_id}",
    response_model=EmployeeResponse # define here.
)
def get_employee(employee_id: int):
    return {
        "id": 101,
        "name": "John",
        "age": 30,
        "email": "john@gmail.com",
        "password": "secret123"
    }
```

FastAPI validates and serializes the response according to `EmployeeResponse`.

The frontend receives json with Password excluded.

```json
{
    "id": 101,
    "name": "John",
    "age": 30,
    "email": "john@gmail.com"
}
```

----------------

## How will you define FastAPI Implementation for large application? 

Solution - `Use of APIRouter`

`FastAPI()` - creates the main application instance. It is the entry point of your backend application.
```py
from fastapi import FastAPI

app = FastAPI()
```

**APIRouter** helps us `organize API endpoints into separate modules / files` instead of defining every endpoint in one file.

For example, we have Users APIs, Product Apis, Employee Apis

**We can create separate router files.**

Below is User Module Router File. Same way we can create for other modules.

```py
from fastapi import APIRouter

router = APIRouter() # Create API Router

@router.get("/users")  # Register API Endpoint with router.
def get_users():
    return ["John", "David"]
```

**Main.py**

`app.include_router()` - Use to include router with main Fast API instance.

```py
from fastapi import FastAPI
from users import router as users_router  # import User Router Module
from employees import router as employees_router

app = FastAPI()

app.include_router(users_router)
app.include_router(employees_router)
```

---------------

## 
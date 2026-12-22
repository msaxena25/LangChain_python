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

**How FastAPI handles normal def**

This is useful for synchronous operations and blocking libraries. FastAPI executes a `normal def` endpoint in an `worker thread pool`.

It doesn't execute directly on the event loop thread.

**How FastAPI handles async def**

FastAPI executes an `async def` endpoint on the `Uvicorn event loop`. When execution reaches await, the coroutine suspends while waiting for response. And event loop can execute other task in the meantime.

------------

## What is meaning of Uvicorn's event loop?

When you run > `uvicorn main:app`

`Uvicorn` `starts the ASGI server` and `manages the asynchronous execution` environment for incoming requests. Typically, it runs an asyncio event loop in its main thread.

FastAPI uses that environment to execute its async endpoints.

## normal def executes in worker thread pool. So What is worker thread pool & where it exists?

When a synchronous request comes in, FastAPI runs this synchronous endpoint in a worker thread.

These worker threads or thread pool `exists in same Python process`. It is managed through `Python's async runtime infrastructure` (FastAPI uses `Starlette` and `AnyIO` for this).

```
Your Computer 
        |
Python process (Uvicorn running your FastAPI app)
        |
Main thread
(Event loop runs here)
Handles asynchronous request processing.

Worker threads (Thread Pool)
Thread 1
Thread 2
Thread 3..
Execute synchronous endpoints.
```

-----------------

## Suppose we have 100 synchornous requests, Will FastAPI create 100 new worker threads?

- FastAPI uses a limited thread pool for synchronous (def) endpoints.
- If 100 requests arrive and 10 worker threads are available, up to 10 synchronous endpoint calls can execute concurrently.
- The remaining requests wait until worker capacity becomes available.

**NOTE** - FastAPI's thread pool is managed through `Starlette/AnyIO`. Its `default thread limiter is typically 40` concurrent thread operations per process. This limit can be configured.

--------------

## What is the difference between ASGI and WSGI, and why does FastAPI use ASGI?

`WSGI and ASGI are interfaces` between Python web servers and Python web framework like FAST API.

### WSGI – Web Server Gateway Interface

WSGI is the `traditional synchronous interface`.

For example, suppose your **Flask application** receives three API requests.

- Request 1 starts processing.
- If it performs a blocking operation, its worker remains occupied.
- Other requests need other available workers to make progress.

Traditional WSGI applications handle requests synchronously, typically `using multiple worker processes or threads` for concurrency.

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
    start_time = time.time() # Request processing before endpoint
    response = await call_next(request) 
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

## How will you handle if background task fails? Suppose email service failed.

This is actually one of the biggest `limitations` of FastAPI's BackgroundTasks. FastAPI does not automatically retry the failed task.

**How do we handle this?**

There are 2 approaches.

`Approach A: Exception handling and logging`

```py
def send_email(email: str):
    try:
        email_service.send(email)
    except Exception as e:
        logger.exception("Email sending failed: %s", e)
```

`Approach B: Use Celery with Redis (recommended for critical tasks)`

For production applications, we can use `Celery` with Redis as a message broker.

```
Frontend > Fast API  (save in database) > Redis Message broker (store email task) > Celery Worker (execute email task) > Email service
```
```py
@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 3},
    retry_backoff=True
)
def send_email(self, email):
    email_service.send(email)
```
-------------

## Can we use BackgroundTask to send email to 1000 Users for offers or updates?

Instead of relying on in-process background tasks, consider a task queue such as:
- Celery
- RQ
- Dramatiq

These can `use separate worker processes` and a `message broker such as Redis`.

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

## What is app.mount() ?

`app.mount()` is used to integrate an independent ASGI application into another application.

**Scenario 1**: Two independent applications running on different ports. so no mount is required here.

**Scenario 2**: We have 2 different applications like admin application and the main application And we want to run admin app from main application itself on a single port. For this we use app.mount().

```py
# main.py
from fastapi import FastAPI
from admin import admin_app # import package of admin app

app = FastAPI()

@app.get("/employees")
def employees():
    return ["John", "David"]

app.mount("/admin", admin_app) # bind with mount.

# You can access admin app via --> localhost:8000/admin/ 
```

### How to package that admin app?

You need to install the admin project as a Python package in the main application's environment, for example `through a Git dependency` or a `locally installed package`.

To create package - we use file `pyproject.toml`. This file defines your project as an installable Python package.

```py
[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"

[project]
name = "admin-app"
version = "0.1.0"
dependencies = ["fastapi"]
```

**Install the Admin package into Main repository**

**Install from a local folder** > `pip install -e ../admin-project`

```
- -e means editable installation.
- ../admin-project is the relative path to the Admin repository.
```

**Install directly from Git**

```bash
pip install git+https://github.com/your-org/admin-project.git
```

-------------

## Scenario -

> Suppose your FastAPI application calls three external APIs: Weather API, Payment API, and User API. You want to add the same authentication header, logging, and error handling to all three outgoing API calls.

### How would you design this so that you don't repeat the same code in all three API calls?

- `Authentication header`: You can configure common headers in an `HTTPX client`.
- `Logging`: `Middleware` is useful for incoming FastAPI requests, but it won't automatically log outgoing calls to Weather, Payment, and User APIs.
- `Error handling`: You should handle outgoing API errors in a reusable `HTTP client wrapper` or API service layer.

**Authentication header**

```py
import httpx

def add_auth_header(request: httpx.Request):
    request.headers["Authorization"] = "Bearer my-secret-token"

client = httpx.AsyncClient(
    event_hooks={
        "request": [add_auth_header]
    }
)
```

**HTTP Client Wrapper Class OR HTTP service layer**

```py
import requests
import logging

logger = logging.getLogger(__name__)

class APIClient:
    def get(self, url):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.json()

        except requests.Timeout:
            logger.error("External API timed out: %s", url)
            raise
        except requests.HTTPError as e:
            logger.error("External API returned an HTTP error: %s", e)
            raise
        except requests.RequestException:
            logger.exception("External API request failed: %s", url)
            raise

client = APIClient()

weather = client.get(weather_url)
payment = client.get(payment_url)
user = client.get(user_url)
```

Notice that we don't repeat error-handling logic in each API call. Suppose the Payment API returns HTTP 503. response.raise_for_status() raises a requests.HTTPError.

Our wrapper catches it, logs the failure, and re-raises it.

**How to use ?**

```py
@app.get("/payment")
def get_payment():
    try:
        return client.get(payment_url) # invokes your reusable HTTP client wrapper.

    # Suppose the external Payment API returns 503, Wrapper will raise it. Execution returns to the endpoint's except block.
    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Payment service is unavailable"
        )
```

--------------

## What are lifespan events?

Lifespan events allow us to execute code at two specific stages of an application's lifecycle:

1. **Startup:** When the FastAPI application starts.
2. **Shutdown:** When the FastAPI application is about to stop.

For example, suppose you have a RAG application and want to load an embedding model only once when the backend starts, instead of loading it for every API request.

That's where lifespan events are useful.

### How do we implement them?

FastAPI provides a `lifespan parameter` that `accepts an asynchronous context manager`.

```py
from fastapi import FastAPI
from contextlib import asynccontextmanager # asynchronous context manager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    print("Application starting...")
    app.state.model = "AI Model Loaded"

    yield

    # Shutdown logic
    print("Application shutting down...")
    app.state.model = None

app = FastAPI(lifespan=lifespan) # connect lifespan with Fast API

@app.get("/predict")
async def predict():
    return {"model": app.state.model}
```

### Understand how it works

```
Startup
Before `yield`
Load AI model, initialize DB connection pool.

`yield`
Application is ready to handle API requests.

Shutdown
After `yield`
Close DB connections, release resources.
```

The important concept is that `yield` separates startup and shutdown logic.

### Why not initialize everything inside the API endpoint?

Every request loads the model again, which is inefficient. Instead, initialize it once during startup and reuse it across requests.

-----------

## What is difference b/w Context Manager and Aync Context Manager?

A `context manager` is a Python mechanism that `automatically manages resource setup and cleanup`.

```py
with open("data.txt", "r") as file:
    content = file.read()
```

`Async Context Manager` does the same thing, `but supports asynchronous setup and cleanup operations`.

It uses: - `async with` instead of with.

```py
async with httpx.AsyncClient() as client:
    response = await client.get(url)
```
-----------------

## Call two external APIs asynchronously

**Scenario:** Your FastAPI endpoint needs to call two external services:

- API 1: Get employee details.
- API 2: Get employee salary details.

Instead of calling them sequentially, we can call both concurrently using `asyncio.gather()`.

**Example using HTTPX:**

```py
import asyncio
import httpx
from fastapi import FastAPI

app = FastAPI()

@app.get("/employee-dashboard")
async def get_dashboard():

    async with httpx.AsyncClient() as client:

        employee_task = client.get(
            "https://api.example.com/employee"
        )

        salary_task = client.get(
            "https://api.example.com/salary"
        )

        employee, salary = await asyncio.gather(
            employee_task,
            salary_task
        )

    return {
        "employee": employee.json(),
        "salary": salary.json()
    }
```

**How does it work?**

1. Both API calls are created.
2. `asyncio.gather()` schedules and waits for both calls concurrently.
3. While one API is waiting for a response, the event loop can make progress on the other.
4. Once both complete, their results are returned.

-------------

## Handle API timeout and retry

**Scenario:** An external API is slow or temporarily unavailable. We don't want our FastAPI endpoint to wait indefinitely.

We handle this using:

- **Timeout:** Maximum time to wait for an API response.
- **Retry:** Attempt the API call again if a temporary failure occurs.

**Example:**

```py
import asyncio
import httpx

async def call_external_api():

    async with httpx.AsyncClient(timeout=5.0) as client:
        for attempt in range(3):
            try:
                response = await client.get(
                    "https://api.example.com/data"
                )

                response.raise_for_status()
                return response.json()

            except (
                httpx.TimeoutException,
                httpx.HTTPStatusError
            ) as exc:

                if attempt == 2:
                    raise exc

                await asyncio.sleep(1)
```

**How does it work?**

1. Each API call has a 5-second timeout.
2. If it times out or returns an HTTP error, we retry.
3. We allow a maximum of 3 attempts.
4. Between attempts, we wait for 1 second.
5. If all attempts fail, we raise the exception.

--------------

## File Upload in FastAPI

FastAPI provides UploadFile and File to handle uploaded files.
- `UploadFile`: Provides access to the uploaded file.
- `File`: Declares that the endpoint expects a file in the request.
- Frontend sends a file using `multipart/form-data`.

```py
from fastapi import FastAPI, UploadFile, File, HTTPException
import os

app = FastAPI()

UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )
    # Combines the folder path and filename to create the complete file path.
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    content = await file.read() # reads the file content.

    with open(file_path, "wb") as f:
        f.write(content)

    return {
        "message": "File uploaded successfully",
        "filename": file.filename
    }
```

**Why use os.path.join()?**

It automatically handles the correct path separator based on the operating system.
- Windows: uploads\resume.pdf
- Linux/Mac: uploads/resume.pdf

-----------------

## File Download in FastAPI

FastAPI provides FileResponse to return files to the frontend.

```py
from fastapi.responses import FileResponse

@app.get("/download/{filename}")
async def download_file(filename: str):

    file_path = os.path.join(UPLOAD_DIR, filename)

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    return FileResponse( # FileResponse streams the file as an HTTP response.
        path=file_path,
        filename=filename,
        media_type="application/pdf"
    )
```

-----------

## Suppose a user uploads a PDF document of 500 MB to your FastAPI application.

**How would you handle this upload efficiently without loading the entire file into memory?**

The key concept here is `chunk-based file reading`.

`content = await file.read()` --> For a 500 MB file, we should not use this: Why? Because this loads the entire file content into memory, potentially consuming 500 MB RAM for a single upload.

```py
file_path = os.path.join(UPLOAD_DIR, file.filename)
with open(file_path, "wb") as f:

    # Walrus Operator `:=`
    while chunk := await file.read(1024 * 1024): # 1 MB chunk size
        f.write(chunk)
```

**What is Walrus Operator `:=` (Assignment + expression evaluation)?**

It allows us to assign a value to a variable and use that value in the same expression.

It does two things:

1. Reads 1 MB from the uploaded file and assigns it to chunk.
2. Checks whether chunk contains data. If yes, the loop continues. If empty, the loop stops.

**Without Walrus Operator**

The same logic can be written as:

```py
while True:
    chunk = await file.read(1024 * 1024)
    if not chunk:
        break
    f.write(chunk)
```

```py
# Here, we calculate the length, assign it to count, and check the condition.
if (count := len([10, 20, 30])) > 2:
    print(count)
```
------
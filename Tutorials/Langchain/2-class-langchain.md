# Python f-string vs Langchain PromptTemplate

Both f-strings and `PromptTemplate` let you insert dynamic values into text. 

But `PromptTemplate` provides additional features useful for building LLM applications.

### Using a Python f-string

```py
topic = "Angular"
level = "beginner"

prompt = f"Explain {topic} for a {level} developer."

print(prompt) # Output: Explain Angular for a beginner developer.
```

### Using LangChain `PromptTemplate`

```py
from langchain_core.prompts import PromptTemplate

prompt_template = PromptTemplate.from_template(
    "Explain {topic} for a {level} developer."
)
result = prompt_template.format(
    topic="Angular",
    level="beginner"
)

print(result) # Output: Explain Angular for a beginner developer.
```

## 2. PromptTemplate over f-string

| Benefit                                | f-string               | PromptTemplate               |
| -------------------------------------- | ---------------------- | ---------------------------- |
| Insert dynamic values                  | Yes                    | Yes                          |
| Reusable template                      | Possible, but manual   | Built in                     |
| Automatically identify input variables | No                     | Yes                          |
| Set default values                     | Manual                 | Supports `partial_variables` |
| Connect directly to LangChain chains   | No      | Yes                          |
| Compose with models using LCEL | No      | Yes                          |

-----

## Diff between PromptTemplate() and PromptTemplate.from_template()

`PromptTemplate()` lets you configure the template explicitly, while `PromptTemplate.from_template()` creates a template directly from a string and automatically detects its variables.

## 1. Using `PromptTemplate()`

You explicitly provide the template and its input variables.

```py
from langchain_core.prompts import PromptTemplate

prompt = PromptTemplate(
    template="Explain {topic} for a {level} developer.",
    input_variables=["topic", "level"]
)

result = prompt.format(topic="Angular", level="beginner")
print(result)

# Output:
# Explain Angular for a beginner developer.
```

## 2. Using `PromptTemplate.from_template()`

LangChain automatically identifies the variables inside `{}`.

```py
from langchain_core.prompts import PromptTemplate

prompt = PromptTemplate.from_template(
    "Explain {topic} for a {level} developer."
).partial(level="beginner")

result = prompt.format(topic="Angular")

print(result)
```

---

# Seperate File for Prompttemplate and load 

LangChain provides a `save()` method to save a `PromptTemplate` to a separate file. You can then load it later instead of defining the prompt again.

One important detail: `prompt.save()` expects a file path string, and LangChain's prompt serialization typically uses a `.json` file.

## 1. Save the prompt — `save_prompt.py`

```py
from langchain_core.prompts import PromptTemplate

prompt = PromptTemplate.from_template(
    "Explain {topic} for a {level} developer."
)

prompt.save("template.json")
```

This saves the prompt configuration to `template.json`.

## 2. Load it later — `main.py`

### load_prompt method older way (deprecated now)

```py
from langchain_core.prompts import load_prompt
prompt = load_prompt("template.json")
```

However, according to the current LangChain documentation, `load_prompt()` is deprecated in `langchain-core` 1.2.21 and scheduled for removal in version 2.0.0.&#x20;

### dumps and loads method

For modern LangChain, serialize and deserialize the prompt using `dumps()` and `loads()`:

```py
from pathlib import Path
from langchain_core.load import dumps, loads

# Save the prompt
Path("template.json").write_text(dumps(prompt), encoding="utf-8")

# Load the prompt
loaded_prompt = loads(
    Path("template.json").read_text(encoding="utf-8")
)

print(loaded_prompt.format(topic="Angular", level="beginner"))
# Output: Explain Angular for a beginner developer.
```

Key takeaway: `prompt.save("template.json")` is valid in older/current compatible versions, but it's deprecated in newer LangChain releases. For new code, prefer `dumps()` and `loads()`.&#x20;

----------

# Messages

In LangChain, messages are used to structure conversations with an LLM. Let's create a simple Gemini chatbot using messages.

### 1. Types of messages

- `SystemMessage` — defines the chatbot's behavior.
- `HumanMessage` — represents the user's message.
- `AIMessage` — represents the model's response.

### 2. Chatbot code using messages

```py
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

load_dotenv()

model = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

messages = [
    SystemMessage(content="You are a helpful Python tutor."),
    HumanMessage(content="What is a Python variable?")
]

response = model.invoke(messages)

print(response.text)
```

### 3. How it works

1. `SystemMessage` sets the chatbot's behavior.
2. `HumanMessage` contains the user's question.
3. `model.invoke(messages)` sends the conversation to Gemini.
4. `response.text` returns only the generated text.

--------

## ChatPromptTemplate

Used for creating chatbots, where we use different type of chat messages like human, ai or tools.

It combines the two concepts you have already learned:

- Chat messages: `SystemMessage`, `HumanMessage`, and `AIMessage`.
- Dynamic variables: placeholders such as `{subject}`, `{topic}`, and `{level}`.

### ChatPromptTemplate example - dynamic variables

```py
from langchain_core.prompts import ChatPromptTemplate

chat_template = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful {subject} tutor."),
    ("human", "Explain {topic} for a {level} developer.")
])

OR 

chat_template = ChatPromptTemplate([
  ("system", "You are a helpful {subject} tutor."),
    ("human", "Explain {topic} for a {level} developer.")
])

OR

chat_template = ChatPromptTemplate([
   SystemMessage(content= "You have good knowledge in {domain}. Lets drive that."),
   HumenMessage(content="Explain topic {topic}")
])

messages = chat_template.invoke({
    "subject": "Python",
    "topic": "variables",
    "level": "beginner"
})

print(messages)
```

To send those messages to Gemini:

```py
response = model.invoke(messages)
print(response.text)
```

----

| `PromptTemplate`                    | `ChatPromptTemplate`                                                       |
| ----------------------------------- | -------------------------------------------------------------------------- |
| Creates a single text prompt.       | Creates a list of chat messages.                                           |
| Uses placeholders like `{topic}`.   | Uses placeholders in messages with roles like `system`, `human`, and `ai`. |
| Best for simple text-based prompts. | Best for chatbots and role-based conversations.                            |
| Example: `"Explain {topic}"`        | Example: `("human", "Explain {topic}")`                                    |

----

# MessagePlaceholder in LangChain

`MessagesPlaceholder` lets you insert a dynamic list of messages or chat history into a `ChatPromptTemplate`.

Instead of hardcoding every conversation message, you pass the messages at runtime.

```py
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

chat_template = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{question}")
])

messages = chat_template.invoke({
    "history": [
        HumanMessage(content="My name is Mohit."),
        AIMessage(content="Hello Mohit!"),
    ],
    "question": "What is my name?"
})

print(messages)
```

Here, `MessagesPlaceholder(variable_name="history")` inserts the messages provided through the `history` variable into the template.

Important: `MessagesPlaceholder` does not store conversation history itself. Your application must maintain the history and pass it into the template.

**`MessagesPlaceholder` is designed to work with `ChatPromptTemplate`, not `PromptTemplate`.**

----

# Structured Output in LangChain

Structured output means asking the LLM to return data in a predefined format, such as a Python dictionary or JSON, instead of free-form text.

## 1. Example without structured output

```py
response = model.invoke("Tell me about Python.")

print(response.text) # Output: Python is a popular programming language...
```

The response is plain text, so extracting specific fields can be difficult.

## Four ways to create this structured output 

1. `TypedDict` — defines the expected structure using Python type hints, without Pydantic validation.
2. `pydantic` - defines the expected structure using Python type hints and ensures that data is correct, type safe, and structured.
3. `JSON Schema` — defines the output structure using a JSON schema dictionary.
4. `Raw JSON / dictionary` — ask the model for JSON and parse it yourself, though this is less reliable.


## Example with structured output using Gemini - pydantic

```py
from pydantic import BaseModel, Field

class Language(BaseModel):
    name: str = Field(description="Programming language name")
    year: int = Field(description="Year it was created")
    creator: str = Field(description="Creator's name")

structured_model = model.with_structured_output(Language)

response = structured_model.invoke(
    "Tell me about Python programming language."
)

print(response)
print(response.name)
print(response.year)
print(response.creator)
```

Example output (values may vary):

```py
# name = "Python"
# year = 1991
# creator = "Guido van Rossum"
```

### 3. How it works

1. `BaseModel` defines the expected data structure.
2. `Field` describes each field.
3. `with_structured_output(Language)` configures the model to return data matching the schema.
4. `invoke()` returns a validated Pydantic object, so you can access fields using dot notation.

### 4. When to use structured output

- Extracting information from text.
- Building APIs that need predictable response fields.
- Classifying customer queries into categories.
- Returning structured data for applications and databases.

Example using `TypedDict`:

```py
from typing_extensions import TypedDict

class Language(TypedDict):
    name: str
    year: int
    creator: str

structured_model = model.with_structured_output(Language)

response = structured_model.invoke(
    "Tell me about Python programming language."
)

print(response["name"])
print(response["year"])
print(response["creator"])
```

Which should you use?

- `Pydantic` — when you need validation and type constraints.
- `TypedDict` — when you need a simple typed structure.
- `JSON Schema` — when you want to define the schema directly as JSON.
- `Manual JSON parsing `— when you want to handle parsing yourself.

For most applications, Pydantic is a good default when validation matters; `TypedDict` is a lightweight alternative.

-----

# Annotated in TypedDict

`Annotated` lets you attach extra information or metadata to a Python type without changing the type itself.

In LangChain, it can be used with `TypedDict` to describe what a field means.

```py
from typing import Annotated
from typing_extensions import TypedDict

class Language(TypedDict):
    name: Annotated[str, "Programming language name"]
    year: Annotated[int, "Year it was created"]

```

Important: `Annotated` itself does not validate data. It attaches metadata that tools such as LangChain can use when defining structured output schemas.

----

# LangChain: Output Parsers in Python

By default, an LLM may return plain text. An Output Parser converts the response generated by an LLM into a structured format that your Python application can understand and use.

### Why do we need output parsers?

- Convert LLM text into usable Python data.
- Enforce an expected output format.
- Connect LLM responses to APIs, databases, and application logic.

A typical chain looks like this:

```py
prompt | model | output_parser
```

## 3. Types of output parsers in LangChain

**Below four are most used parser with langhchain.**

- StrOutputParser
- JsonOutputParser
- PydanticOutputParser
- StructuredOutputParser

**Below are less used parsers -**

- ListOutputParser
- NumberedListOutputParser
- BooleanOutputParser
- DatetimeOutputParser

## StrOutputParser — plain text

Purpose: Convert a model's response into a regular Python string.

```py
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

prompt = ChatPromptTemplate.from_template(
    "Explain {topic} in two sentences."
)

model = ChatOpenAI(model="gpt-4.1-mini")

# embed parser in chain.
chain = prompt | model | StrOutputParser()

result = chain.invoke({"topic": "Python decorators"})

print(result)
```
Without StrOutputParser, a chat model normally returns an AIMessage object. With it, you get the message's text content as a string.

---

## StructuredOutputParser — schema-described JSON

This parser appears frequently in older LangChain tutorials. It uses `ResponseSchema` definitions to describe the expected fields and parses the response into a dictionary.

Note - StructuredOutputParser is in langchain main package not in langchain_core package. langchain_core is primary for very core feature of langchain that are mostly used.

```py
from langchain.output_parsers import ResponseSchema, StructuredOutputParser

response_schemas = [
    ResponseSchema( name="name", description="Product name"),
    ResponseSchema(name="price", description="Product price"),
]

parser = StructuredOutputParser.from_response_schemas(response_schemas)
template = PromptTemplate() # give ur template

chain = template | model | parser

result = chain.invoke()
print(result)
```

For new applications, Pydantic-based structured output is generally a better choice when field types and validation matter.

---

## PydanticOutputParser — structured and validated data

Purpose: Parse an LLM response into a Pydantic model, validating the fields against a defined schema.

This is especially useful when your Python application depends on specific field types and constraints.

Benefits - 

- Strict schema enforcement
- Type safety
- Easy validation
- Seamless integration

```py
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

class Person(BaseModel):
    name: str = Field(description="Name of person"),
    age: int = Field(gt=18),
    city: str = Field(description="name of city")

parser = PydanticOutputParser(pydantic_object=Person)

template = PromptTemplate(
    template:  "Generate name, city and age of fictional {place} person \n
    {format_instruction}",
    input_variables=['place'],
    partial_variables={'format_instruction' : parser.get_format_instructions()}
)

chain = template | model | parser

chain.invoke({'place': 'indian'})

```

`pydanticParser.get_format_instructions()` 

- generates instructions describing the expected output format for the LLM.
- describes the expected JSON structure, defined in schema.
- Pass this in the template's {format_instruction} variable and that is automatically populated.

----
# LangGraph Conversational Memory & Persistence

## Scenario - 

Suppose a user is having a conversation with an AI application about a particular product. The application uses LangGraph to manage the conversational workflow.

The user has an ongoing conversation but leaves the application. After five days, the user returns and wants to continue the same conversation from where they left off.

**How would you implement this functionality in LangGraph? How would you resume the previous conversation and what role does memory play in this scenario?**

I would implement this using `LangGraph Checkpointing` and `Thread Management`.

LangGraph `provides a persistence mechanism through checkpointers`, which allows us to save the graph's state at different execution points and resume the conversation later.

### Create a shared conversation state

```py
class ConversationState(TypedDict):
    messages: list
    product_id: str
    conversation_summary: str
```

### Configure a Checkpointer

LangGraph supports checkpointers such as:
- `InMemorySaver` – For development and testing.
- `SqliteSaver` – For local persistent storage.
- `PostgresSaver` – For production-oriented persistent storage.

**For a production application, I would prefer PostgreSQL or another supported persistent checkpointer backend.**

The checkpointer automatically saves snapshots of graph state during execution.

### First interaction – User starts a conversation

The React frontend calls your Python backend `/api/chat` with use query.

### The backend generates a unique thread ID.

```py
import uuid
thread_id = str(uuid.uuid4()) # generate new thread Id

config = {  # Create config
    "configurable": {
        "thread_id": thread_id 
    }
}
response = graph.invoke(
    {"messages": [HumanMessage(content=message)]},
    config=config       # Pass config with invoke
)

# return response and thread id to frontend
return {
    "thread_id": thread_id,
    "response": response["messages"][-1].content
}
```

### Store this Thread Id

Frontend can store this thread id to local storage. OR We can store this thread Id to database.

### User returns after five days

When the user opens the same conversation, Frontend retrieves the existing ID and Pass that thread Id with next conversation.

### Backend retrieves the previous conversation

FastAPI backend receives the thread ID and passes it to LangGraph. Because the same thread_id is used, LangGraph's `checkpointer` retrieves the previously saved state and continues the conversation.

## Implement PostgresSaver Checkpointer

Package  - langgraph.checkpoint.postgres

```py
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import StateGraph

# Configure persistent checkpointer
with PostgresSaver.from_conn_string(DB_URI) as checkpointer:

    checkpointer.setup()

    graph = builder.compile(
        checkpointer=checkpointer
    )
    # interaction with config
    graph.invoke(
        {"messages": [HumanMessage(content="Tell me about Product A")]},
        config=config
    )
```

---------------------

# Azure Storage service -  How to use?

## 1. Required package?

```bash
pip install azure-identity azure-storage-blob
```

| Package              | Purpose                                                                                        |
| -------------------- | ---------------------------------------------------------------------------------------------- |
| `azure-identity`     | Provides authentication classes such as `ClientSecretCredential` and `DefaultAzureCredential`. |
| `azure-storage-blob` | Provides classes to connect to Blob Storage, access containers, and download/upload files.     |

Think of it this way:

- `azure-identity` verifies who your application is.
- `azure-storage-blob` allows your authenticated application to access files.

## 2. Do we need to create a Service Principal?

If you use `ClientSecretCredential`, yes, you need an `Entra ID application identity` with a service principal.

A Service Principal is an identity that allows your application (rather than an individual user) to authenticate with Azure.

The typical setup is:

1. Register an application in Microsoft Entra ID.
2. Azure creates an associated Service Principal in that tenant.
3. Generate a client secret for the application.
4. Assign the Service Principal the required Blob Storage role, such as `Storage Blob Data Reader`.
5. Use its credentials in your Python application.

You will receive:

| Variable              | Meaning                   |
| --------------------- | ------------------------- |
| `AZURE_CLIENT_ID`     | Application/client ID     |
| `AZURE_TENANT_ID`     | Microsoft Entra tenant ID |
| `AZURE_CLIENT_SECRET` | Application secret        |
| `AZURE_STORAGE_URL`   | Blob Storage account URL  |

**Microsoft Entra Tenant ID** is a unique identifier (UUID) assigned to your account's identity directory in Microsoft Entra ID (formerly `Azure Active Directory`). It identifies which tenant / organisation should authenticate the application.

Example AZURE_STORAGE_URL:

```
https://mystorageaccount.blob.core.windows.net
```

## 3. Complete Python code to connect to Azure Blob Storage

Let's write the code step by step.

**Step 1: Read credentials from environment variables**

Never hardcode credentials in your Python source code. These environment variables should be configured in your local .env file or Azure App Service configuration.

```py
import os

client_id = os.environ["AZURE_CLIENT_ID"]
tenant_id = os.environ["AZURE_TENANT_ID"]
client_secret = os.environ["AZURE_CLIENT_SECRET"]
account_url = os.environ["AZURE_STORAGE_URL"]
```

**Step 2: Create the authentication credential**

```py
from azure.identity import ClientSecretCredential

credentials = ClientSecretCredential(
    client_id=client_id, # identifies your application
    client_secret=client_secret, # roves that your application is authorized to authenticate as that identity
    tenant_id=tenant_id # identifies your Microsoft Entra tenant
)
```
The `ClientSecretCredential` object obtains an access token from Microsoft Entra ID when required.

**Step 3: Create BlobServiceClient**

BLOB stands for `Binary Large Object`.

This creates the connection to your Azure Storage Account.

```py
from azure.storage.blob import BlobServiceClient

blob_service_client = BlobServiceClient(
    account_url=account_url,
    credential=credentials # we pass the `credentials` object here, not the individual client ID and secret.
)
```

**Step 4: Get the container client**

```py
container_name = "storagecommoncontainer"

container_client = blob_service_client.get_container_client(
    container=container_name
)
```
A container is like a folder that holds multiple files.

**Step 5: Get the specific blob and download it**

```py
blob_name = "sample3.pdf"

blob_client = container_client.get_blob_client(
    blob=blob_name
)

data = blob_client.download_blob().readall()
```

Here:

- `get_blob_client()` gets a reference to the particular file.
- `download_blob()` starts downloading it.
- `readall()` reads the complete downloaded content into memory as bytes.

At this point, `data` contains the binary content of the PDF. It is not yet extracted text.

After this, you can pass `documents` to your existing text splitter, embedding model, and ChromaDB pipeline.

## 5. What is the role of Azure RBAC here?

This is an important part that interviewers may ask.

Suppose your application successfully authenticates using `ClientSecretCredential`. Does that automatically mean it can download every file from Blob Storage?

**No.**

You must assign the Service Principal an appropriate role.

For downloading documents, you generally assign:

`Storage Blob Data Reader`

You can assign this role at:

- Storage Account level, or
- Specific Container level.

This follows the principle of least privilege: give the application only the access it needs.

## 6. What changes when we deploy to Azure App Service?

There is one important distinction between local development and production.

| Environment       | Recommended authentication                        |
| ----------------- | ------------------------------------------------- |
| Local development | `ClientSecretCredential` or Azure CLI credentials |
| Azure App Service | Managed Identity with `DefaultAzureCredential`    |

In production, you generally don't need to create and maintain a client secret for your application.

Instead:

1. Enable Managed Identity on Azure App Service.
2. Assign it `Storage Blob Data Reader` on the storage account or container.
3. Use `DefaultAzureCredential`.

Example:

```py
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

account_url = os.environ["AZURE_STORAGE_URL"]

credential = DefaultAzureCredential()

blob_service_client = BlobServiceClient(
    account_url=account_url,
    credential=credential
)
```

## 7. Remember this complete flow for interviews

```
Python Application (Azure App Service)
                |
                v
       Authentication
       (Managed Identity)
                |
                v
         Microsoft Entra ID
                |
                v
        Access Token Issued
                |
                v
        Azure RBAC Validation
                |
                v
         Azure Blob Storage
                |
                v
        Get Container Client
                |
                v
          Get Blob Client
                |
                v
          Download PDF
                |
                v
         Temporary File
                |
                v
           PyPDFLoader
                |
                v
          Extract Content
                |
                v
             Chunking
                |
                v
          Generate Embeddings
                |
                v
             ChromaDB
```

----------

## Retrieve all files from a particular Azure Blob Storage

You can use `container_client.list_blobs()` to retrieve all files from a particular Azure Blob Storage container and print their names.

```py
# List all blobs
blobs = container_client.list_blobs() # container_client we defined above.

# Print file names
for blob in blobs:
    print(blob.name)

market_report.pdf
insurance_policy.pdf
customer_details.pdf
financial_report.pdf
```

## Download multiple PDFs from Azure Blob Storage (how to get multiple blob data)

You can use list_blobs() to get all filenames and then `loop through them` to download multiple files using download_blob().

```py
blobs = container_client.list_blobs() # get  blob list
for blob in blobs:
     # Process only PDF files
    if blob.name.endswith(".pdf"):
         # Get blob client
        blob_client = container_client.get_blob_client(blob.name)
        # Download file content
        data = blob_client.download_blob().readall()
```

## Upload File or Blob

```py
import os

container_client = blob_service_client.get_container_client(
    container="storagecommoncontainer"
)

file_path = "documents/market_report.pdf" # local file path

blob_name = os.path.basename(file_path)

# create blob client
blob_client = container_client.get_blob_client(
    blob=blob_name
)

with open(file_path, "rb") as file: # open file and read data
    blob_client.upload_blob( # upload
        file,
        overwrite=True
    )

print("File uploaded successfully!")
```

# Multiple file upload

```py
folder_path = "documents" # take folder path
for filename in os.listdir(folder_path): # get all files by os.listdir

    file_path = os.path.join(folder_path, filename)

    if os.path.isfile(file_path):
        blob_client = container_client.get_blob_client(
            blob=filename
        )
        with open(file_path, "rb") as file:
            blob_client.upload_blob(
                file,
                overwrite=True
            )

        print(f"Uploaded: {filename}")
```

# What is Azure Functions?

**Azure Functions is a serverless compute service that allows us to execute code in specific triggers without managing the underlying server infrastructure.**

In simple words, you write a Python function, and Azure executes it automatically when a particular event happens or when a scheduled time arrives.

For example, in your RAG application:

- A new PDF is uploaded to Blob Storage.
- An Azure Function gets triggered.
- It downloads the PDF.
- Extracts its content.
- Generates embeddings.
- Updates the vector database.

You don't need to keep a Python script running continuously on a server waiting for new files.

## What are Triggers in Azure Functions?

A trigger defines **when an Azure Function should execute**.

## **A. Timer Trigger**

Executes a function `at a scheduled time`, similar to a cron job.

Examples:

- Every Sunday at midnight.
- Every day at 2 AM.
- Every 30 minutes.

Example: You want to refresh your market research documents every Sunday.

```
        Timer Trigger
       (Every Sunday)
              |
              v
       Azure Function
              |
              v
      Fetch New Documents
              |
              v
       Process Documents
              |
              v
        Generate Embeddings
              |
              v
        Update ChromaDB
```

Python example:

```py
import azure.functions as func

app = func.FunctionApp()

@app.timer_trigger(
    schedule="0 0 2 * * 0", # six-field NCRONTAB expression
    arg_name="mytimer",
    use_monitor=True
)
def weekly_document_ingestion(mytimer: func.TimerRequest):

    print("Starting weekly document ingestion")

    # Fetch documents from Azure Blob Storage
    # Detect new or modified documents
    # Generate embeddings
    # Update vector database
```

The schedule above uses a six-field NCRONTAB expression and represents Sunday at 2 AM UTC.

## **B. Blob Trigger**

Executes a function when a new or updated blob is detected.

Example: A user uploads a new insurance policy PDF to Azure Blob Storage.

```
     User Uploads PDF
             |
             v
      Azure Blob Storage
             |
             v
         Blob Trigger
             |
             v
       Azure Function
             |
             v
        Download PDF
             |
             v
       PyPDFLoader
             |
             v
          Chunking
             |
             v
         Embeddings
             |
             v
          ChromaDB
```

Python example:

```py
@app.blob_trigger(
    arg_name="myblob",
    path="market-reports/{name}",
    connection="AzureWebJobsStorage"
)
def process_document(myblob: func.InputStream):

    print(f"Processing file: {myblob.name}")

    data = myblob.read()

    # Process document content
```

Here:

- `path` identifies the container and blob pattern.
- `{name}` captures the blob name.
- `myblob.read()` reads the blob content.

Note: This example uses the Azure Functions Blob Trigger binding, which monitors the configured storage location. The function can use the incoming bytes directly or save them temporarily before passing a local path to `PyPDFLoader`.

## **C. HTTP Trigger**

Executes a function when an HTTP request is received.

Example: Another application calls your Azure Function through an HTTP endpoint.

```
React Application
       |
       v
 HTTP Request
       |
       v
  Azure Function
       |
       v
  Execute Python Logic
       |
       v
  HTTP Response
```

Example:

```py
@app.route(
    route="hello",
    methods=["GET"]
)
def hello(req: func.HttpRequest):

    return func.HttpResponse(
        "Hello from Azure Functions!"
    )
```

Other triggers you may encounter include Queue Trigger, Service Bus Trigger, and Event Hub Trigger.

# Azure Functions vs Azure App Service

This is a very common interview question.

| Azure Functions                          | Azure App Service                          |
| ---------------------------------------- | ------------------------------------------ |
| Runs event-driven or scheduled functions | Hosts complete web applications and APIs   |
| Suitable for background jobs             | Suitable for FastAPI, Flask, Django        |
| Trigger-based execution                  | Usually continuously available web hosting |
| Serverless execution model               | Managed application hosting                |
| Example: Weekly PDF processing           | Example: Python RAG backend API            |

Think of your application:

- `React` → Azure Static Web Apps.
- `Python FastAPI` → Azure App Service.
- `Weekly document processing` → Azure Functions.

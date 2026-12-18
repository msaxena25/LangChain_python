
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


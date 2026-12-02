from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders.parsers import RapidOCRBlobParser
from pathlib import Path

from constant import EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP, VECTOR_STORE_PATH

path = Path('docs')
pdf_documents = list(path.glob('*.pdf'))

if not pdf_documents:
    raise FileNotFoundError("No PDF documents found in docs folder.")

print("Total PDF documents:", len(pdf_documents))

embedding_model = OllamaEmbeddings(model=EMBEDDING_MODEL)

vector_store = None

splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE, 
            chunk_overlap=CHUNK_OVERLAP
            )


# If I load all 5 documents at once with DirectoryLoader, that loaded successfully.
# Chunks are also created successfully
# But It was taking big time to generate embeddings and save to vector store.
# Solution: Load documents one by one and create chunks and embeddings one by one.

def load_document(pdf_document):
    print("Loading document:", pdf_document.name)
    loader = PyPDFLoader(
    pdf_document,
    mode='page',
    extract_images=True,
    images_parser=RapidOCRBlobParser()
    )
    documents = loader.load()
    print("Total pages loaded:", len(documents))
    return documents

def create_chunks(documents):
    print("Creating chunks...")
    chunks = splitter.split_documents(documents)
    print("Total chunks created:", len(chunks))
    return chunks

def embed_and_store(chunks):
    print("Creating embeddings and store...")
    global vector_store
    if vector_store is None:
        vector_store = FAISS.from_documents(
            chunks,
            embedding_model
        )
    else:
        vector_store.add_documents(chunks)

     # Save vector index
    if vector_store is not None:
        vector_store.save_local(VECTOR_STORE_PATH)
        print("Vector index saved to", VECTOR_STORE_PATH)



# loop over all pdf documents and process them
for pdf_document in pdf_documents:
    documents = load_document(pdf_document)
    chunks = create_chunks(documents)
    embed_and_store(chunks)

   

print("\nAll PDFs processed successfully!")
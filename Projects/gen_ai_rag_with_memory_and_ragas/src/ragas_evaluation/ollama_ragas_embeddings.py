from ragas.embeddings import BaseRagasEmbedding
from langchain_ollama import OllamaEmbeddings
from src.rag.constant import EMBEDDING_MODEL

class OllamaRagasEmbeddings(BaseRagasEmbedding):

    def __init__(self):
        super().__init__() # Call the constructor of the base class.
        self.model = OllamaEmbeddings(model=EMBEDDING_MODEL)

    def embed_text(self, text, **kwargs):
        return self.model.embed_query(text)

    async def aembed_text(self, text, **kwargs):
        return await self.model.aembed_query(text)
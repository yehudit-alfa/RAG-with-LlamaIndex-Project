import os
from dotenv import load_dotenv
load_dotenv()
from netfree_unstrict_ssl import unstrict_ssl
unstrict_ssl()
#---------Loading---------------
from pathlib import Path
from llama_index.core import SimpleDirectoryReader

# פונקציה שמזהה מאיזה כלי הקובץ הגיע לפי שם התיקייה שלו
def get_file_metadata(file_path: str):
    path = Path(file_path)
    tool_name = "cursor" if ".cursor" in path.parts else "kiro"
    return {
        "tool": tool_name,
        "file_name": path.name,
        "full_path": str(path)
    }
# קריאת הקבצים שנוצרו בפרויקט
reader = SimpleDirectoryReader(
    input_files=[
        ".cursor/notes/spec.md",
        ".cursor/rules/ui_guidelines.md",
        ".kiro/steering/decisions.md",
        ".kiro/steering/timeline.md"
    ],
    file_metadata=get_file_metadata
)

# טעינת המידע לתוך אובייקטים של Documents
documents = reader.load_data()
print(f"✅ Loaded {len(documents)} documents successfully!")

#---------Chunking---------------
from llama_index.core.node_parser import SentenceSplitter
node_parser = SentenceSplitter(chunk_size=500, chunk_overlap=20)

nodes = node_parser.get_nodes_from_documents(
    documents=documents, show_progress=True
)

print(f"✅ Created {len(nodes)} nodes successfully!")
#---------Embedding---------------
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.core import Settings
cohere_api_key = os.getenv("COHERE_API_KEY")
embed_model = CohereEmbedding(
    api_key=cohere_api_key,
    model_name="embed-english-v3.0",
    input_type="search_document",
)
Settings.embed_model = embed_model
#---------Indexing and Saving---------------
from pinecone import Pinecone
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.core import VectorStoreIndex, StorageContext

PINECONE_API_KEY = os.environ["PINECONE_API_KEY"]
pc = Pinecone(api_key=PINECONE_API_KEY)

# התחברות לאינדקס שנוצר ידנית באתר!
pinecone_index = pc.Index("rag-project-index")

# הגדרת ה-Vector Store 
pinecone_vector_store = PineconeVectorStore(pinecone_index=pinecone_index)

# הגדרת הקשר האחסון
storage_context = StorageContext.from_defaults(vector_store=pinecone_vector_store)
# יצירת האינדקס ושמירת הנתונים בפנים 
index = VectorStoreIndex(
    nodes,
    storage_context=storage_context,
    embed_model=embed_model
)


import os
import json
import gradio as gr
from dotenv import load_dotenv
load_dotenv()

from netfree_unstrict_ssl import unstrict_ssl
unstrict_ssl()

from pinecone import Pinecone
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.llms.cohere import Cohere
from llama_index.core import VectorStoreIndex, Settings, PromptTemplate
from llama_index.core.postprocessor import SimilarityPostprocessor
from llama_index.core.response_synthesizers import get_response_synthesizer, ResponseMode
from llama_index.core.workflow import Event, Workflow, step, StartEvent, StopEvent

# --- הגדרות בסיסיות ומודלים ---
COHERE_API_KEY = os.getenv("COHERE_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")

embed_model = CohereEmbedding(
    api_key=COHERE_API_KEY,
    model_name="embed-english-v3.0",
    input_type="search_query",
)
Settings.embed_model = embed_model

# שימוש במודל command-r המעודכן שתומך ב-Chat API
llm = Cohere(api_key=COHERE_API_KEY, model="command-r-08-2024")

pc = Pinecone(api_key=PINECONE_API_KEY)
pinecone_index = pc.Index("rag-project-index")
vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
index = VectorStoreIndex.from_vector_store(vector_store=vector_store)

retriever = index.as_retriever(similarity_top_k=6)
postprocessor = SimilarityPostprocessor(similarity_cutoff=0.1)

# פרומפט RAG רגיל (סמנטי)
TEXT_QA_TEMPLATE = PromptTemplate(
    """You are a precise assistant. Answer the user's question using ONLY the context provided below.

    CRITICAL RULE: You must reply strictly in the SAME language as the user's question. 
    If the question is in Hebrew, your entire answer MUST be in Hebrew. 
    If the question is in English, your entire answer MUST be in English.
    Do not mix languages.

    Context:
    {context_str}

    Question:
    {query_str}

    Answer:"""
)

response_synthesizer = get_response_synthesizer(
    llm=llm,
    text_qa_template=TEXT_QA_TEMPLATE,
    response_mode=ResponseMode.COMPACT
)

# --- 1️⃣ הגדרת אירועים (Events)  ---

class RetrievalEvent(Event):
    nodes: list
    query: str

class ValidationEvent(Event):
    filtered_nodes: list
    query: str

class StructuredQueryEvent(Event):
    """אירוע ניתוב: השאלה מתאימה לשליפה מובנית מתוך קובץ ה-JSON"""
    query: str


# ---  בניית ה-Workflow עם מנגנון ה-Router  ---

class RAGWorkflow(Workflow):
    
    @step
    async def route_query(self, ev: StartEvent) -> RetrievalEvent | StructuredQueryEvent | StopEvent:
        """שלב ה-Router: מחליט האם לנתב לחיפוש סמנטי או למבנה הנתונים המובן (JSON)"""
        user_query = ev.get("query")
        
        if not user_query or user_query.strip() == "":
            return StopEvent(result="נא להזין שאלה תקינה.")
            
        print(f"[Router] Analyzing query: '{user_query}'")
        
        # פרומפט קצר שמפעיל את ה-LLM כנתב (Router)
        routing_prompt = f"""
        Analyze the user's query and decide which routing option is best:
        - Choose 'STRUCTURED' if the query asks for a full list of items, specific rules/guidelines, warnings, or time-based logs/decisions.
        - Choose 'SEMANTIC' if the query asks a regular, conversational question like "how to do something", definitions, or general text content.

        User Query: {user_query}
        
        Reply with exactly one word: either STRUCTURED or SEMANTIC.
        """
        
        # שימוש ב-predict/apredict העדכניים שתואמים ל-Chat API החדש של Cohere
        try:
            route_decision = str(await llm.apredict(PromptTemplate(routing_prompt))).strip().upper()
        except Exception:
            route_decision = str(llm.predict(PromptTemplate(routing_prompt))).strip().upper()
            
        print(f"[Router] LLM Decision: {route_decision}")
        
        if "STRUCTURED" in route_decision:
            print("[Router] Routing to Structured Data Extraction Path (JSON)")
            return StructuredQueryEvent(query=user_query)
        else:
            print("[Router] Routing to Semantic Search Path (Pinecone RAG)")
            nodes = retriever.retrieve(user_query)
            return RetrievalEvent(nodes=nodes, query=user_query)

    @step
    async def process_structured_query(self, ev: StructuredQueryEvent) -> StopEvent:
        """שלב החילוץ המובנה: קורא את ה-JSON ומנסח תשובה מדויקת ומלאה"""
        print("[Workflow] Loading extracted_data.json...")
        
#קריאת הקובץ json המובנה שנוצר בתהליך החילוץ הקודם
        if os.path.exists("extracted_data.json"):
            with open("extracted_data.json", "r", encoding="utf-8") as f:
                json_data = json.load(f)
        else:
            return StopEvent(result="שגיאה: קובץ הנתונים המובנים לא נמצא.")
            
        # בניית פרומפט מיוחד המגיש ל-LLM את ה-JSON המלא לצורך תשובה מדויקת
        structured_qa_prompt = f"""
        You are a highly precise assistant. You are given a structured JSON containing all project decisions, rules, and warnings.
        Use ONLY this JSON data to answer the user's question completely and accurately. Do not leave out any relevant items.

        CRITICAL RULE: You must reply strictly in the SAME language as the user's question. 
        If the question is in Hebrew, your entire answer MUST be in Hebrew. 
        If the question is in English, your entire answer MUST be in English.

        Structured Data (JSON):
        {json.dumps(json_data['items'], indent=2, ensure_ascii=False)}

        User Question: {ev.query}

        Answer:"""
        
        # התאמה ל-Chat API 
        try:
            response = await llm.apredict(PromptTemplate(structured_qa_prompt))
        except Exception:
            response = llm.predict(PromptTemplate(structured_qa_prompt))
            
        return StopEvent(result=str(response))

    @step
    async def validate(self, ev: RetrievalEvent) -> ValidationEvent | StopEvent:
        """שלב 2 (המסלול הסמנטי): ולידציית רלוונטיות"""
        print(f"[Workflow] Validating {len(ev.nodes)} semantic nodes...")
        filtered_nodes = postprocessor.postprocess_nodes(ev.nodes)
        
        if not filtered_nodes:
            return StopEvent(result="מצטער, לא מצאתי מידע רלוונטי מספיק בקבצי הפרויקט כדי לענות על כך.")
            
        return ValidationEvent(filtered_nodes=filtered_nodes, query=ev.query)

    @step
    async def synthesize(self, ev: ValidationEvent) -> StopEvent:
        """שלב 3 (המסלול הסמנטי): ניסוח תשובה סופית ב-RAG"""
        print("[Workflow] Generating semantic response with LLM...")
        response = response_synthesizer.synthesize(ev.query, nodes=ev.filtered_nodes)
        return StopEvent(result=str(response))


# --- הפעלת השרת וממשק המשתמש ---
rag_workflow = RAGWorkflow(timeout=30)

async def chat(message, history):
    result = await rag_workflow.run(query=message)
    return result

demo = gr.ChatInterface(
    fn=chat,
    title="🤖 Advanced Hybrid RAG Chat System (With Routing)",
    description="Ask anything. The system will automatically route queries to semantic search or structured extraction.",
)

if __name__ == "__main__":
    demo.launch()
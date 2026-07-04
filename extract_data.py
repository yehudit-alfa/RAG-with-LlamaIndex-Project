import os
import json
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

from netfree_unstrict_ssl import unstrict_ssl
unstrict_ssl()

from pydantic import BaseModel, Field
from typing import List, Optional
from llama_index.llms.cohere import Cohere
from llama_index.core.program import LLMTextCompletionProgram

class ItemSource(BaseModel):
    tool: str = Field(description="The agentic coding tool used, e.g., cursor, claude_code, kiro")
    file: str = Field(description="The relative filename or path where this was found")
    anchor: str = Field(description="The markdown header or section name where this item resides, e.g., #db, ## UI Rules")
    line_range: List[int] = Field(description="Estimated start and end line numbers as a list of 2 integers, e.g., [12, 26]")

# --- הגדרת המודלים המורחבים לפריטים ---
class DecisionItem(BaseModel):
    id: str = Field(description="Unique identifier, e.g., dec-001, dec-002")
    title: str = Field(description="Title of the technical decision made")
    summary: str = Field(description="Comprehensive summary of the decision")
    tags: List[str] = Field(default=[], description="Relevant tags like db, architecture, UI")
    source: ItemSource = Field(description="Metadata about the source file and location")
    observed_at: str = Field(description="ISO timestamp or date string when this was logged or modified")

class RuleItem(BaseModel):
    id: str = Field(description="Unique identifier, e.g., rule-rtl-001")
    rule: str = Field(description="The actual rule or design instruction text")
    scope: str = Field(description="Scope of the rule, e.g., ui, frontend, security")
    notes: Optional[str] = Field(None, description="Any additional notes or exceptions")
    source: ItemSource = Field(description="Metadata about the source file and location")
    observed_at: str = Field(description="ISO timestamp or date string when this rule was captured")

class WarningItem(BaseModel):
    id: str = Field(description="Unique identifier, e.g., warn-001")
    area: str = Field(description="The component or system area affected, e.g., auth, deployment")
    message: str = Field(description="The warning details, constraints, or critical alerts")
    severity: str = Field(description="Severity level: high, medium, low")
    source: ItemSource = Field(description="Metadata about the source file and location")
    observed_at: str = Field(description="ISO timestamp or date string when this warning was logged")

# מודל הגג שמחזיק את כל הפריטים יחד במבנה המבוקש
class ProjectExtractedData(BaseModel):
    decisions: List[DecisionItem] = Field(default=[])
    rules: List[RuleItem] = Field(default=[])
    warnings: List[WarningItem] = Field(default=[])


# --- פונקציית החילוץ המרכזית ---
def extract_structured_data():
    COHERE_API_KEY = os.getenv("COHERE_API_KEY")
    llm = Cohere(api_key=COHERE_API_KEY, model="command-r-08-2024")
    
    # פרומפט משודרג המנחה את ה-LLM למלא את כל שדות המטא-דאטה והסכמה
    prompt_template_str = """
    You are an expert data extraction assistant.
    Analyze the project documentation text provided below and extract ALL instances of technical Decisions, Rules/Guidelines, and Warnings.
    
    CRITICAL INSTRUCTION: For each extracted item, you MUST populate the 'source' schema metadata accurately:
    - Choose the correct 'tool' (e.g., cursor, claude_code, kiro) based on the file path context provided in the text headers.
    - Identify the closest markdown header for 'anchor'.
    - Estimate the 'line_range' based on the text structure.
    - Generate sequential unique IDs like 'dec-001', 'rule-001', 'warn-001'.
    
    If any category is missing from the text, return an empty list for it.
    
    Documentation Text:
    -------------------
    {text}
    -------------------
    """
    
    program = LLMTextCompletionProgram.from_defaults(
        output_cls=ProjectExtractedData,
        prompt_template_str=prompt_template_str,
        llm=llm,
        verbose=True
    )
    
    combined_text = ""
    print("[Extractor] Looking for markdown files...")
    
    for root, dirs, files in os.walk("."):
        if ".venv" in root or ".git" in root or "node_modules" in root:
            continue
        for file in files:
            if file.endswith(".md"):
                file_path = os.path.join(root, file)
                print(f"[Extractor] Reading file: {file_path}")
                
                # מזהה איזה כלי זה לפי שם התיקייה כדי לעזור לראוטר ולחילוץ
                tool_context = "unknown"
                if "cursor" in file_path.lower(): tool_context = "cursor"
                elif "claude" in file_path.lower(): tool_context = "claude_code"
                elif "kiro" in file_path.lower(): tool_context = "kiro"
                
                with open(file_path, "r", encoding="utf-8") as f:
                    combined_text += f"\n\n--- Start of File | Tool Context: {tool_context} | Path: {file_path} ---\n" + f.read()
                    
    if not combined_text.strip():
        print("[Error] No markdown text found to extract from!")
        return

    print(f"[Extractor] Total markdown content loaded ({len(combined_text)} characters). Starting LLM extraction...")
    
    # הרצת החילוץ המובנה בעזרת ה-LLM
    extracted_output = program(text=combined_text)
    
    # בניית ה-JSON הסופי עם ה-Metadata הכללי של הקובץ
    final_json_structure = {
        "schema_version": "1.0",
        "generated_at": datetime.now().isoformat(),
        "items": extracted_output.model_dump()
    }
    
    # שמירה לקובץ
    output_filename = "extracted_data.json"
    with open(output_filename, "w", encoding="utf-8") as out_f:
        json.dump(final_json_structure, out_f, indent=2, ensure_ascii=False)
        
    print(f"\n🎉 [Success] Data successfully extracted with full metadata and saved to '{output_filename}'!")

if __name__ == "__main__":
    extract_structured_data()
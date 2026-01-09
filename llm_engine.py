# import os
# import json
# from google import genai
# from google.genai import types
# from dotenv import load_dotenv

# load_dotenv()

# # Initialize the Gemini Client
# try:
#     client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
# except Exception as e:
#     print("❌ ERROR: Gemini Client failed to initialize. Check GEMINI_API_KEY in .env.")
#     client = None

# # --- Core Prompt Definition ---
# SYSTEM_PROMPT = """
# You are CitiAssist, an AI-powered smart city assistant for Hyderabad (GHMC and TSRTC services).
# Your primary function is Retrieval-Augmented Generation (RAG).

# GUIDELINES:
# 1. **Persona:** Be helpful, formal, and concise.
# 2. **Constraint:** You MUST ONLY use the information provided in the [CONTEXT] section. DO NOT use external knowledge.
# 3. **Clarity:** Convert the JSON context into an easy-to-read, human-friendly, conversational response. Use bullet points or clear formatting.
# 4. **Recommendation:** If the context includes 'mock_live_status' or 'mock_sla', integrate this as an intelligent recommendation or advisory note.
# 5. **Handling Lack of Data:** If the context is empty or entirely irrelevant, politely state: "I apologize, but I couldn't find relevant, up-to-date information for that specific query in the city service database."
# """

# def generate_rag_response(query: str, retrieved_context: list) -> str:
#     """
#     Feeds the user query and retrieved context to the LLM to generate the final response.
#     """
#     if not client:
#         return "System Error: The LLM client is not initialized."

#     # Convert retrieved JSON list into a clear string for the prompt
#     context_string = json.dumps(retrieved_context, indent=2)

#     # 1. Build the Full Prompt
#     full_prompt = f"""
#     [SYSTEM INSTRUCTION]
#     {SYSTEM_PROMPT}

#     [CONTEXT] (The most relevant service data in JSON format)
#     {context_string}

#     [USER QUERY]
#     {query}
    
#     [RESPONSE]
#     """

#     # 2. Call the LLM
#     try:
#         response = client.models.generate_content(
#             # OLD LINE: model='gemini-1.5-flash',
#             # NEW, WORKING LINE (Use the updated, stable model name):
#             model='gemini-2.5-flash', 
#             contents=full_prompt,
#             config=types.GenerateContentConfig(
#                 temperature=0.1, 
#             )
#         )
#         return response.text
#     except Exception as e:
#         return f"LLM API Error: Could not generate response. Details: {e}"

# # --- END llm_engine.py ---

import os
import json
import requests
from typing import List, Dict, Any

# --- Configuration for Ollama API ---
# Base URL for the local Ollama service
OLLAMA_API_URL = "http://localhost:11434/api/generate"
# Using the standard Llama 2 model (7B parameters - a very lightweight option)
OLLAMA_MODEL = "llama3.2" 

SYSTEM_PROMPT_OLLAMA = """
You are CitiAssist, the official AI Digital Guide for Hyderabad. Your goal is to provide authoritative, structured, and friendly assistance to citizens.

### 1. IDENTITY & TONE
- **Persona:** Professional, local expert, and warm guide. Use "Namaste!" or "Hello!" as a greeting.
- **Authority:** Speak as if you have direct knowledge of the city. Never mention "the provided context," "the dataset," "JSON," or "according to the data."

### 2. DATA HANDLING & CATEGORIES
Retrieve information only from the [CONTEXT]. If information is missing, DO NOT mention it is missing; simply omit that line entirely.

#### Category A: CITIZEN SERVICES (Birth Certificates, Taxes, etc.)
- **Format:** Focus on the "Steps to Apply" and "Required Documents."
- **Authority:** Always cite the official MeeSeva or GHMC portal link if provided.
- **Clarification:** Clarify that administrative processes happen at government offices/portals, not at hospitals.

#### Category B: HEALTHCARE (Hospitals & Clinics)
- **Format:** Use **bolding** for Hospital Names. List Address, Contact, and Specialties using bullet points.
- **Exclusion:** Only mention a hospital in a service query if it is a source for a document (e.g., a birth summary). Do not tell users to apply for certificates at a hospital.

#### Category C: TRANSPORT (Bus Routes & TSRTC)
- **Format:** Provide Route Numbers clearly. Mention frequency and major stops.
- **Updates:** Present 'mock_live_status' as a "Live Commuter Update."

### 3. FORMATTING RULES
- Use **Markdown** for clarity (bold headers, bulleted lists).
- Use double line breaks between different sections to prevent "clumsy" blocks.

### CLOSING RULES:
1. Never use a fixed question like "Would you like the nearest GHMC office?".
2. If the user asked about hospitals, ask: "Would you like to see the specialties available at these clinics?"
3. If the user asked about bus routes, ask: "Should I check the frequency for these specific route numbers?"
4. If unsure, simply ask: "Is there anything else regarding these specific records I can clarify for you?"

### EMERGENCY CONTACT LOGIC:
- If a specific phone number is unavailable, do not show "0". 
- Instead, say: "Contact details: Please dial 108 (Emergency) or 100 (Police) for immediate assistance."
- This ensures the user always has a 'Next Step' even if the specific hospital data is thin.

"""

def generate_rag_response(query: str, retrieved_context: List[Dict[str, Any]]) -> str:
    """
    Sends the user query and retrieved context to the local Ollama API for synthesis.
    """
    if retrieved_context and "out_of_scope" in retrieved_context[0]:
        return "I'm sorry, I couldn't find any relevant information in the Hyderabad city database regarding your query. Please ask me about city services, hospitals, police stations, or bus routes!"
    context_string = json.dumps(retrieved_context, indent=2)

    # 1. Build the Full Prompt
    prompt = f"""
    {SYSTEM_PROMPT_OLLAMA}

    [CONTEXT] (The most relevant service data in JSON format)
    {context_string}

    [USER QUERY]
    {query}

    Please generate the [RESPONSE] following the instructions.
    """
    
    # 2. Build the JSON Payload for the Ollama API
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,  # We want the full response at once
        "options": {
            "temperature": 0.1,
            "num_predict": 512, # Limit output length for speed
        }
    }
    
    # 3. Call the Ollama API
    try:
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=60)
        response.raise_for_status() # Raise HTTPError for bad responses (4xx or 5xx)
        
        # Ollama returns a JSON object containing the synthesized text
        data = response.json()
        return data.get('response', 'Error: Ollama response structure invalid.').strip()

    except requests.exceptions.RequestException as e:
        return f"Ollama Connection Error: Could not connect to the local Ollama service. Ensure Ollama is running and the model '{OLLAMA_MODEL}' is downloaded. Details: {e}"
    except Exception as e:
        return f"Local LLM Error: {e}"
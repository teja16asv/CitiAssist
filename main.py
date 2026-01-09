
# from fastapi import FastAPI
# from pydantic import BaseModel
# # Added this import for CORS
# from fastapi.middleware.cors import CORSMiddleware 
# from retrieval import semantic_retrieve_data
# from llm_engine import generate_rag_response

# app = FastAPI(
#     title="CitiAssist AI Backend",
#     description="AI-Powered Smart City Information & Recommendation Assistant"
# )

# # --- NEW: CORS CONFIGURATION ---
# # This tells FastAPI to allow requests from your React frontend
# origins = [
#     "http://localhost:3000",
#     "http://127.0.0.1:3000",
# ]

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=origins,     # Allows your React app to connect
#     allow_credentials=True,
#     allow_methods=["*"],       # Allows POST, OPTIONS, GET, etc.
#     allow_headers=["*"],       # Allows headers like 'Content-Type'
# )
# # --- END CORS CONFIGURATION ---

# class QueryRequest(BaseModel):
#     query: str

# @app.get("/")
# def read_root():
#     return {"message": "Welcome to CitiAssist Backend. Use the /api/query endpoint."}

# @app.post("/api/query")
# async def process_query(request: QueryRequest):
#     user_query = request.query
#     retrieved_data = semantic_retrieve_data(user_query, max_results=3)
#     final_response = generate_rag_response(user_query, retrieved_data)
    
#     return {
#         "query": user_query,
#         "answer": final_response,
#         "source_data_chunks": retrieved_data
#     }









# from fastapi import FastAPI
# from pydantic import BaseModel
# from retrieval import semantic_retrieve_data
# from llm_engine import generate_rag_response

# app = FastAPI(
#     title="CitiAssist AI Backend",
#     description="AI-Powered Smart City Information & Recommendation Assistant"
# )

# class QueryRequest(BaseModel):
#     query: str

# @app.get("/")
# def read_root():
#     return {"message": "Welcome to CitiAssist Backend. Use the /api/query endpoint."}

# @app.post("/api/query")
# async def process_query(request: QueryRequest):
#     """
#     Main endpoint for the RAG workflow.
#     """
#     user_query = request.query
    
#     # 1. Retrieval (R) - Semantic Search using ChromaDB
#     retrieved_data = semantic_retrieve_data(user_query, max_results=3)
    
#     # 2. Generation (G) - LLM Synthesis
#     final_response = generate_rag_response(user_query, retrieved_data)
    
#     return {
#         "query": user_query,
#         "answer": final_response,
#         "source_data_chunks": retrieved_data # Optional: shows the user/dev the source data
#     }
    
# # --- END main.py ---

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware 
from retrieval import semantic_retrieve_data
from llm_engine import generate_rag_response

app = FastAPI(title="CitiAssist AI", description="State-aware Smart City Assistant")

origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

session_memory = {
    "last_data": None,
    "follow_up_offered": False,
    "last_topic": None
}

class QueryRequest(BaseModel):
    query: str

@app.post("/api/query")
async def process_query(request: QueryRequest):
    global session_memory
    user_input = request.query.strip().lower()

    if user_input in ["yes", "yeah", "sure", "ok", "yep"]:
        if session_memory["follow_up_offered"] and session_memory["last_data"]:
            res = generate_rag_response(
                f"The user confirmed they want more details about {session_memory['last_topic']}. Provide full contact info.", 
                session_memory["last_data"]
            )
            session_memory["follow_up_offered"] = False 
            return {"answer": res, "source_data_chunks": session_memory["last_data"]}
        else:
            return {
                "answer": "I'm sorry, I'm not sure what you're referring to. Could you please specify which service or location you'd like to know more about?",
                "source_data_chunks": []
            }

    retrieved_data = semantic_retrieve_data(request.query)
    
    if retrieved_data and "out_of_scope" in retrieved_data[0]:
        session_memory = {"last_data": None, "follow_up_offered": False, "last_topic": None}
        return {
            "answer": "I don't recognize that request. Please ask about Hyderabad's civic services, hospitals, or transit.", 
            "source_data_chunks": []
        }

    final_response = generate_rag_response(request.query, retrieved_data)
    
    session_memory["last_data"] = retrieved_data
    session_memory["last_topic"] = request.query
    session_memory["follow_up_offered"] = "?" in final_response 

    return {
        "answer": final_response,
        "source_data_chunks": retrieved_data
    }
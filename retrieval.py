# from vector_db_manager import CHROMADB_COLLECTION
# import json

# def semantic_retrieve_data(query: str, max_results: int = 3) -> list:
#     """
#     Performs a semantic search and filters out irrelevant 'junk' queries.
#     """
    
#     if CHROMADB_COLLECTION.count() == 0:
#         return [{"error": "Database not initialized."}]

#     results = CHROMADB_COLLECTION.query(
#         query_texts=[query],
#         n_results=max_results,
#         include=['metadatas', 'distances'] 
#     )
    
#     retrieved_chunks = []
    
#     # --- STRICTOR THRESHOLD ---
#     # 0.0 to 0.7: Excellent match
#     # 0.7 to 1.2: Likely relevant
#     # > 1.3: Probably junk/irrelevant
#     THRESHOLD = 1.3 
    
#     if results and results['metadatas'] and results['metadatas'][0]:
#         for metadata_dict, distance in zip(results['metadatas'][0], results['distances'][0]):
            
#             # Only proceed if the match is mathematically strong enough
#             if distance < THRESHOLD: 
#                 try:
#                     json_string = metadata_dict.get("record_json")
#                     original_record = json.loads(json_string) 
#                     retrieved_chunks.append(original_record)
#                 except Exception as e:
#                     print(f"Error deserializing metadata: {e}")
#                     continue
    
#     # If no chunks passed the threshold, return a special flag
#     if not retrieved_chunks:
#         return [{"out_of_scope": True}]
    
#     return retrieved_chunks



from vector_db_manager import CHROMADB_COLLECTION
import json
import re

def semantic_retrieve_data(query: str, max_results: int = 5) -> list:
    if CHROMADB_COLLECTION.count() == 0:
        return [{"error": "Database not initialized."}]

    # 1. Perform standard semantic search
    results = CHROMADB_COLLECTION.query(
        query_texts=[query],
        n_results=max_results,
        include=['metadatas', 'distances'] 
    )
    
    # 2. Extract potential location keywords from the query (e.g., "Kompally")
    # This regex looks for capitalized words or known localities
    localities = re.findall(r'\b[A-Z][a-z]+\b|\bkompally\b|\bkukatpally\b|\bkothapet\b', query.lower())
    
    retrieved_chunks = []
    THRESHOLD = 1.3 # Reject weak vector matches
    
    if results and results['metadatas'] and results['metadatas'][0]:
        for metadata_dict, distance in zip(results['metadatas'][0], results['distances'][0]):
            if distance < THRESHOLD:
                try:
                    json_string = metadata_dict.get("record_json")
                    original_record = json.loads(json_string)
                    
                    # --- KEYWORD VALIDATION STEP ---
                    # If the user mentioned a specific location, verify it exists in the address
                    if localities:
                        record_text = json_string.lower()
                        # If NONE of the user's mentioned localities appear in this record, skip it
                        if not any(loc in record_text for loc in localities):
                            continue # This prevents Kothapet results appearing for Kompally queries
                    
                    retrieved_chunks.append(original_record)
                except Exception as e:
                    continue
    
    if not retrieved_chunks:
        return [{"out_of_scope": True}]
    
    return retrieved_chunks[:3] # Return top 3 verified results
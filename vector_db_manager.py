# import json
# import chromadb
# from chromadb.utils import embedding_functions
# from data_loader import load_all_data # Assuming data_loader.py exists and works
# from pathlib import Path

# # --- Configuration ---
# CHROMA_PATH = "./chroma_db_citiassist"
# COLLECTION_NAME = "city_data_index"
# # Hugging Face Model for semantic embedding
# EMBEDDING_MODEL_NAME = 'all-MiniLM-L6-v2' 

# def get_data_corpus(record: dict) -> str:
#     """Creates a single searchable text block (the corpus) from a JSON record."""
#     # This text is what the embedding model will read and convert to a vector.
#     title = record.get('title', record.get('route_number', 'Service/Route'))
#     keywords = ', '.join(record.get('keywords', []))
#     procedure = record.get('procedure', '')
    
#     # Concatenate the most descriptive fields
#     return f"Service: {title}. Keywords: {keywords}. Details: {procedure}"

# def build_chroma_index():
#     """Initializes ChromaDB, checks if data is indexed, and indexes if necessary."""
    
#     # 1. Initialize Chroma Client and Embedding Function
#     client = chromadb.PersistentClient(path=CHROMA_PATH)
#     # Chroma will automatically download and use the Hugging Face model locally
#     hf_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBEDDING_MODEL_NAME)
    
#     # 2. Load Raw Data
#     all_raw_data = load_all_data()
#     # Combine all records into one master list
#     FULL_RECORDS = []
#     for key in all_raw_data:
#         FULL_RECORDS.extend(all_raw_data[key])
        
#     if not FULL_RECORDS:
#         print("❌ Cannot build index: No raw data found.")
#         return client.get_or_create_collection(name=COLLECTION_NAME, embedding_function=hf_ef)

#     # 3. Create/Get Collection and Check if Indexed
#     collection = client.get_or_create_collection(name=COLLECTION_NAME, embedding_function=hf_ef)
    
#     if collection.count() == len(FULL_RECORDS):
#         print(f"✅ Chroma Index already contains {collection.count()} documents. Skipping indexing.")
#         return collection

#     print(f"Indexing {len(FULL_RECORDS)} documents into ChromaDB...")
    
#     # 4. Prepare Data for Chroma Batch Add
#     documents = [get_data_corpus(record) for record in FULL_RECORDS]
#     metadatas = FULL_RECORDS # Store the original JSON dicts as metadata
#     ids = [f"doc_{i}" for i in range(len(documents))]
    
#     # Clear old data and Add new data
#     collection.delete(ids=collection.get()['ids']) 
#     collection.add(
#         documents=documents,
#         metadatas=metadatas,
#         ids=ids
#     )
#     print(f"✅ Indexing complete. Total documents: {collection.count()}")
#     return collection

# # Initialize the index manager once when the module loads
# CHROMADB_COLLECTION = build_chroma_index()
# # --- END vector_db_manager.py ---



import chromadb
from chromadb.utils import embedding_functions
from data_loader import load_all_data # Assuming data_loader.py exists
from pathlib import Path
import json

# --- Configuration ---
CHROMA_PATH = "./chroma_db_citiassist"
COLLECTION_NAME = "city_data_index"
# Hugging Face Model for semantic embedding
EMBEDDING_MODEL_NAME = 'all-MiniLM-L6-v2' 

def get_data_corpus(record: dict) -> str:
    """Creates a single searchable text block (the corpus) from a JSON record."""
    # This text is what the embedding model will read and convert to a vector.
    # We include all relevant, descriptive fields here.

    if 'Hospital_Name' in record:
        name = record.get('Hospital_Name', 'Unknown Hospital')
        loc = record.get('Location', 'Hyderabad')
        spec = record.get('Specialties', 'General Care')
        fac = record.get('Facilities', 'Medical Services')
        cat = record.get('Hospital_Category', 'General')
        
        # This string is what the embedding model reads to "understand" the hospital
        return f"Hospital: {name}. Category: {cat}. Location: {loc}. Specialties: {spec}. Facilities: {fac}."
    title = record.get('title', record.get('route_number', 'Service/Route'))
    keywords = ', '.join(record.get('keywords', []))
    procedure = record.get('procedure', '')
    
    # Concatenate the most descriptive fields
    return f"Service: {title}. Keywords: {keywords}. Details: {procedure}"

def build_chroma_index():
    """Initializes ChromaDB, checks if data is indexed, and indexes if necessary."""
    
    # 1. Initialize Chroma Client and Embedding Function
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    # Chroma will automatically download and use the Hugging Face model locally
    hf_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBEDDING_MODEL_NAME)
    
    # 2. Load Raw Data
    all_raw_data = load_all_data()
    # Combine all records into one master list
    FULL_RECORDS = []
    for key in all_raw_data:
        FULL_RECORDS.extend(all_raw_data[key])
        
    if not FULL_RECORDS:
        print("❌ Cannot build index: No raw data found.")
        # Return an empty collection object to avoid errors later
        return client.get_or_create_collection(name=COLLECTION_NAME, embedding_function=hf_ef)

    # 3. Create/Get Collection and Check if Indexed
    collection = client.get_or_create_collection(name=COLLECTION_NAME, embedding_function=hf_ef)
    
    expected_count = len(FULL_RECORDS)
    
    # Check if we already have the correct number of documents indexed
    if collection.count() == expected_count:
        print(f"✅ Chroma Index already contains {collection.count()} documents. Skipping indexing.")
        return collection

    # If the count is wrong or zero, we need to re-index.
    print(f"Indexing {expected_count} documents into ChromaDB...")
    
    # --- FIX FOR VALUE ERROR ---
    # **FIX:** Only try to delete documents if the collection is not empty.
    # Get current IDs without fetching all data (include=[])
    try:
        current_ids = collection.get(include=[])['ids'] 
        if current_ids:
            print(f"Clearing {len(current_ids)} existing documents from index...")
            # This line will now only run if there are IDs to delete
            collection.delete(ids=current_ids) 
    except Exception as e:
        # Handle cases where the collection structure might be corrupt or new
        print(f"Warning during pre-delete cleanup: {e}. Attempting to proceed with fresh add.")
    # --- END OF FIX ---
    
    # 4. Prepare Data for Chroma Batch Add
    documents = [get_data_corpus(record) for record in FULL_RECORDS]
    
    # --- FIX: SERIALIZE METADATA TO JSON STRING ---
    # We must convert the Python dictionary (FULL_RECORDS) into a JSON string 
    # for each item, as ChromaDB cannot handle nested lists/dicts directly in metadata values.
    # We will deserialize it back in retrieval.py.
    metadatas_serialized = []
    for record in FULL_RECORDS:
        # 1. Convert the entire record dictionary to a JSON string
        serialized_record = json.dumps(record) 
        # 2. Store this string under a key like 'record_json'
        metadatas_serialized.append({"record_json": serialized_record})

    ids = [f"doc_{i}" for i in range(len(documents))]
    
    # 5. Add new data to the collection
    collection.add(
        documents=documents,
        metadatas=metadatas_serialized, # USE THE SERIALIZED LIST
        ids=ids
    )
    print(f"✅ Indexing complete. Total documents: {collection.count()}")
    return collection

# Initialize the index manager once when the module loads
CHROMADB_COLLECTION = build_chroma_index()
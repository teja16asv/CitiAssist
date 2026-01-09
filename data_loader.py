import json
from pathlib import Path

# Define the directory where your JSON files are stored
DATA_DIR = Path("data")

# Global variable to hold the loaded data
CITY_DATA = {}

def load_all_data():
    """
    Loads all JSON files from the 'data' directory into a single dictionary.
    This runs once when the application starts.
    """
    global CITY_DATA
    
    if CITY_DATA:
        print("Data already loaded.")
        return CITY_DATA

    print(f"Loading data from {DATA_DIR}...")
    
    # We define the expected file names
    files_to_load = {
        "services": "ghmc_services.json",
        "buses": "bus_routes.json",
        "complaints": "complaints.json",
        "hospitals": "hospitals_filtered.json",
    }
    
    for key, filename in files_to_load.items():
        file_path = DATA_DIR / filename
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                try:
                    CITY_DATA[key] = json.load(f)
                    print(f"✅ Loaded {len(CITY_DATA[key])} entries for {key}.")
                except json.JSONDecodeError:
                    print(f"❌ Error: Failed to load JSON from {filename}. Check file syntax.")
                    CITY_DATA[key] = []
        else:
            print(f"❌ Warning: Data file not found: {filename}")
            CITY_DATA[key] = []

    return CITY_DATA

# Call the function immediately to load data when the module is imported
load_all_data()

# Example test function (can be removed later)
def get_data_keys():
    """Returns the keys of the loaded data for verification."""
    return list(CITY_DATA.keys())

# --- END data_loader.py ---
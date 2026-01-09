import pandas as pd
import json
import os

def convert_hospitals_to_json(csv_file='hospital_directory.csv', output_file='data/hospitals_filtered.json'):
    # 1. Load the dataset
    print(f"Reading {csv_file}...")
    df = pd.read_csv(csv_file)

    # 2. Apply Filters
    # - State: Andhra Pradesh (Full State)
    # - District: Hyderabad (Located in Telangana)
    print("Filtering for Andhra Pradesh and Hyderabad...")
    
    # Filter for all hospitals in Andhra Pradesh
    is_ap = df['State'] == 'Andhra Pradesh'
    
    # Filter specifically for Hyderabad district in Telangana
    is_hyd = (df['State'] == 'Telangana') & (df['District'] == 'Hyderabad')
    
    # Combine the filters (OR logic)
    df_filtered = df[is_ap | is_hyd].copy()

    # 3. Data Cleaning
    # JSON does not support 'NaN' (Not a Number), so we replace them with empty strings or "N/A"
    df_filtered = df_filtered.fillna("")

    # 4. Convert to List of Dictionaries
    hospital_data = df_filtered.to_dict(orient='records')

    # 5. Save to JSON
    # Ensure the 'data' directory exists
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(hospital_data, f, indent=4)

    print(f"✅ Success! Created {output_file} with {len(hospital_data)} records.")
    return output_file

if __name__ == "__main__":
    convert_hospitals_to_json()
import pandas as pd
import numpy as np

# Feature definition
FEATURE_COLUMNS = [
    'Temperature_C', 'Colour_HU', 'Zinc_mgL', 'Lead_mgL', 'Mercury_mgL', 'Iron_mgL', 
    'Manganese_mgL', 'BOD_mgL', 'COD_mgL', 'Phenols_mgL', 'OilGrease_mgL', 
    'Pesticides_mgL', 'Total_Coliform_CFU', 'Fecal_Coliform_CFU', 'Phytoplankton_count', 
    'Zooplankton_count', 'Alpha_Emitter_pCil', 'Cadmium_mgL', 'Chromium_mgL', 
    'Copper_mgL', 'Nitrate_mgL', 'Odour_Intensity', 'Taste_Intensity', 'Turbidity_NTU', 
    'pH', 'Sulphate_mgL', 'Fluoride_mgL', 'Beta_Emitter_pCil'
]

def generate_data(n_samples, filename):
    np.random.seed(n_samples) # varied seed
    data = {}
    for col in FEATURE_COLUMNS:
        if 'pH' in col:
            data[col] = np.random.uniform(0, 14, n_samples)
        elif 'Temperature' in col:
            data[col] = np.random.uniform(0, 40, n_samples)
        elif 'Count' in col or 'Intensity' in col:
            data[col] = np.random.randint(0, 100, n_samples)
        else:
            data[col] = np.random.uniform(0, 10, n_samples)
    
    df = pd.DataFrame(data)
    
    # Create mixed conditions
    # First half 'cleaner', second half 'dirtier'
    half = n_samples // 2
    
    # Cleaner
    df.loc[:half, 'pH'] = np.random.uniform(6.5, 8.5, len(df.loc[:half]))
    df.loc[:half, 'Turbidity_NTU'] = np.random.uniform(0, 5, len(df.loc[:half]))
    
    # Dirtier
    df.loc[half:, 'pH'] = np.random.choice([np.random.uniform(0, 6), np.random.uniform(9, 14)], len(df.loc[half:]))
    df.loc[half:, 'Turbidity_NTU'] = np.random.uniform(5, 20, len(df.loc[half:]))
    
    df.to_csv(filename, index=False)
    print(f"Generated {filename} with {n_samples} samples.")

if __name__ == "__main__":
    generate_data(50, 'sample_50.csv')
    generate_data(100, 'sample_100.csv')
    generate_data(500, 'sample_500.csv')

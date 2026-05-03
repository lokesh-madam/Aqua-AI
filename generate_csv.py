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

# Generate synthetic data
np.random.seed(42)
n_samples = 200 # 100 each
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

# Create logic for potable (roughly similar to app) to ensure we have distinct classes if running model
# But user just wants "mixed" input. 
# We'll rely on the app's internal logic to predict them as such, 
# BUT if the user wants "labelled" data, that's different.
# "combination portable and non portable" usually means the *results* should be mixed.
# I will generate random data which inherently produces mixed results.
# To be safe, I'll tweak some rows to be "perfect" (potable) and some "toxic" (non-potable).

# Potable-ish conditions: pH 6.5-8.5, Low Turbidity, Low metals
clean_indices = range(0, 100)
df.loc[clean_indices, 'pH'] = np.random.uniform(6.5, 8.5, 100)
df.loc[clean_indices, 'Turbidity_NTU'] = np.random.uniform(0, 4, 100)
df.loc[clean_indices, 'Temperature_C'] = np.random.uniform(10, 25, 100)
df.loc[clean_indices, 'Sulphate_mgL'] = np.random.uniform(0, 200, 100)

# Non-Potable conditions: Extreme pH, High Turbidity, High Metals
dirty_indices = range(100, 200)
df.loc[dirty_indices, 'pH'] = np.random.choice([np.random.uniform(0, 6), np.random.uniform(9, 14)], 100)
df.loc[dirty_indices, 'Turbidity_NTU'] = np.random.uniform(6, 20, 100)

df.to_csv('mixed_water_data.csv', index=False)
print("CSV generated.")

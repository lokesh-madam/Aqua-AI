import streamlit as st
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report, roc_curve, auc
from sklearn.preprocessing import StandardScaler

# --- Page Config ---
st.set_page_config(
    page_title="Water Quality Analysis",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Premium Look ---
st.markdown("""
<style>
    .reportview-container {
        background: #f0f2f6;
    }
    .main .block-container {
        padding-top: 2rem;
    }
    h1 {
        color: #0066cc;
    }
    h2 {
        color: #004d99;
    }
    .stButton>button {
        color: white;
        background-color: #0066cc;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# --- Constants & Config ---
FEATURE_COLUMNS = [
    'Temperature_C', 'Colour_HU', 'Zinc_mgL', 'Lead_mgL', 'Mercury_mgL', 'Iron_mgL', 
    'Manganese_mgL', 'BOD_mgL', 'COD_mgL', 'Phenols_mgL', 'OilGrease_mgL', 
    'Pesticides_mgL', 'Total_Coliform_CFU', 'Fecal_Coliform_CFU', 'Phytoplankton_count', 
    'Zooplankton_count', 'Alpha_Emitter_pCil', 'Cadmium_mgL', 'Chromium_mgL', 
    'Copper_mgL', 'Nitrate_mgL', 'Odour_Intensity', 'Taste_Intensity', 'Turbidity_NTU', 
    'pH', 'Sulphate_mgL', 'Fluoride_mgL', 'Beta_Emitter_pCil'
]

TARGET_COLUMN = 'Potability' # Assuming standard target name, or 'Potable'

# --- Helper Functions ---

@st.cache_data
def load_or_generate_data():
    """Tries to load water_data.csv, otherwise generates synthetic data for demo."""
    try:
        # Try loading a standard CSV name if it exists
        df = pd.read_csv('water_potability.csv')
        # Check if columns match, if not, try to map or warn
        missing_cols = [c for c in FEATURE_COLUMNS if c not in df.columns]
        if missing_cols:
             # Basic check failed, fallback to synthetic
             st.warning(f"Dataset found but missing columns: {missing_cols}. Using synthetic data for demonstration.")
             raise FileNotFoundError
        return df
    except FileNotFoundError:
        # Generate Synthetic Data
        np.random.seed(42)
        n_samples = 1000
        data = {}
        for col in FEATURE_COLUMNS:
            if 'pH' in col:
                data[col] = np.random.uniform(0, 14, n_samples)
            elif 'Temperature' in col:
                data[col] = np.random.uniform(0, 40, n_samples)
            elif 'Count' in col or 'Intensity' in col:
                data[col] = np.random.randint(0, 100, n_samples)
            else:
                data[col] = np.random.uniform(0, 10, n_samples) # Generic range
        
        df = pd.DataFrame(data)
        # Synthetic Target based on some rule to make it learnable
        df[TARGET_COLUMN] = (
            (df['pH'].between(6.5, 8.5)) & 
            (df['Temperature_C'] < 30) & 
            (df['Turbidity_NTU'] < 5)
        ).astype(int)
        
        # Add some noise
        noise_idx = np.random.choice(n_samples, int(n_samples*0.1), replace=False)
        df.loc[noise_idx, TARGET_COLUMN] = 1 - df.loc[noise_idx, TARGET_COLUMN]
        
        return df

@st.cache_resource
def train_model(df):
    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]
    
    # Handle missing values if any (simple imputation)
    X = X.fillna(X.mean())
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Using Gradient Boosting as it was identified as Best Model (0.88 accuracy)
    model = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42)
    model.fit(X_train, y_train)
    
    score = model.score(X_test, y_test)
    
    return model, score, X_test, y_test

# --- Main App ---

def main():
    st.title("💧 Water Quality Analysis & Prediction")
    st.markdown("### Real-time Machine Learning Analysis for Potability")

    # 1. Data Loading
    with st.spinner('Loading Data & Model...'):
        df = load_or_generate_data()
        model, acc_score, X_test, y_test = train_model(df)
    
    if df.shape[0] == 1000: # Heuristic for synthetic data
        st.info("ℹ️ Running in Demo Mode with Synthetic Data. Place 'water_potability.csv' in the folder for real analysis.")

    # 2. Sidebar - Input Mode
    mode = st.sidebar.radio("Input Mode", ["Single Manual Input", "Batch Prediction"])

    if mode == "Single Manual Input":
        st.sidebar.header("User Input Parameters")
        st.sidebar.markdown("Adjust the values below to test potability.")
        
        user_inputs = {}
        for col in FEATURE_COLUMNS:
            min_val = float(df[col].min())
            max_val = float(df[col].max())
            mean_val = float(df[col].mean())
            
            min_val = max(0.0, min_val - (min_val * 0.1))
            max_val = max_val + (max_val * 0.1)
            
            user_inputs[col] = st.sidebar.number_input(
                f"{col}", 
                min_value=0.0, 
                max_value=10000.0, 
                value=mean_val,
                step=0.1,
                format="%.2f"
            )
        input_df = pd.DataFrame([user_inputs])

    else: # Batch Prediction
        st.sidebar.header("Batch Input")
        uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])
        
        input_df = None
        
        if uploaded_file is not None:
            try:
                input_df = pd.read_csv(uploaded_file)
                # Validation
                missing_cols = [c for c in FEATURE_COLUMNS if c not in input_df.columns]
                if missing_cols:
                    st.warning(f"⚠️ Uploaded CSV is missing {len(missing_cols)} columns (e.g., {missing_cols[:3]}). Filling with average values.")
                    for col in missing_cols:
                        input_df[col] = df[col].mean()
            except Exception as e:
                st.error(f"Error reading file: {e}")
            else:
                 if input_df is not None:
                    st.sidebar.success(f"Processing **{len(input_df)}** samples from uploaded file.")
        



        else:
            st.sidebar.markdown("---")
            st.sidebar.markdown("### 📥 Download Test Data")
            c1, c2, c3 = st.sidebar.columns(3)
            with c1:
                with open("sample_50.csv", "rb") as f:
                    st.download_button("50", f, "sample_50.csv", "text/csv")
            with c2:
                with open("sample_100.csv", "rb") as f:
                    st.download_button("100", f, "sample_100.csv", "text/csv")
            with c3:
                with open("sample_500.csv", "rb") as f:
                    st.download_button("500", f, "sample_500.csv", "text/csv")
        


            num_samples = st.sidebar.slider("Number of Random Samples", min_value=10, max_value=1000, value=100, step=10)
            
            if st.sidebar.button("Generate Samples"):
                # Grab balanced random samples to ensure mix of Potable/Non-Potable
                n_each = num_samples // 2
                n_remainder = num_samples % 2
                
                # Separate classes
                if TARGET_COLUMN in df.columns:
                    df_potable = df[df[TARGET_COLUMN] == 1]
                    df_non_potable = df[df[TARGET_COLUMN] == 0]
                    
                    # Sample from each
                    # Use replace=True if requested size is larger than available class samples
                    s1 = df_potable.sample(n_each + n_remainder, replace=(len(df_potable) < (n_each + n_remainder)), random_state=np.random.randint(0, 10000))
                    s2 = df_non_potable.sample(n_each, replace=(len(df_non_potable) < n_each), random_state=np.random.randint(0, 10000))
                    
                    input_df = pd.concat([s1, s2]).sample(frac=1).copy() # Shuffle
                else:
                     # Fallback if no target column (unlikely for training data)
                     if num_samples > df.shape[0]:
                        input_df = df.sample(num_samples, replace=True).copy()
                     else:
                        input_df = df.sample(num_samples).copy()

                if TARGET_COLUMN in input_df.columns:
                    input_df = input_df.drop(columns=[TARGET_COLUMN])
                st.sidebar.success(f"Generated {num_samples} random samples (Balanced Mix)!")

    # 3. Prediction & Results
    if input_df is not None:
        # Preprocessing: Fill NA if needed (model expects clean data, though we did simple imputation in training)
        # Ideally we use the same imputer, but for this demo we'll do simple mean fill or 0 fill
        input_df_clean = input_df[FEATURE_COLUMNS].fillna(0) # Simple fallback
        
        if mode == "Single Manual Input":
             # Predict
            prediction = model.predict(input_df_clean)[0]
            probability = model.predict_proba(input_df_clean)[0][1] 

            st.divider()
            col1, col2 = st.columns([1, 2])
            with col1:
                st.subheader("Prediction Result")
                if prediction == 1:
                    st.success("✅ **POTABLE**")
                    st.metric(label="Confidence Score", value=f"{probability:.2%}")
                else:
                    st.error("❌ **NOT POTABLE**")
                    st.metric(label="Confidence Score", value=f"{probability:.2%}")
            with col2:
                st.info("The model predicts potability based on the provided chemical parameters.")
                
        else: # Batch Mode
            st.divider()
            st.subheader("Batch Prediction Results")
            
            predictions = model.predict(input_df_clean)
            probabilities = model.predict_proba(input_df_clean)[:, 1]
            
            results_df = input_df.copy()
            results_df['Prediction'] = ["POTABLE" if p == 1 else "NOT POTABLE" for p in predictions]
            results_df['Confidence'] = probabilities
            
            # Formatting for display
            def color_pred(val):
                color = '#d4edda' if val == "POTABLE" else '#f8d7da' # Greenish vs Reddish
                return f'background-color: {color}'

            st.dataframe(
                results_df.style.map(color_pred, subset=['Prediction'])
                .format({"Confidence": "{:.2%}"})
            )
            
            # Summary Metrics for Batch
            st.markdown("### Batch Summary")
            b_col1, b_col2 = st.columns(2)
            potable_count = sum(predictions)
            total_count = len(predictions)
            
            b_col1.metric("Potable Samples", f"{potable_count} / {total_count}")
            b_col2.metric("Non-Potable Samples", f"{total_count - potable_count} / {total_count}")


            st.divider()
             # Download Button
            
            @st.cache_data
            def convert_df(df):
                return df.to_csv(index=False).encode('utf-8')

            csv = convert_df(results_df)

            st.download_button(
                label="Download Predictions as CSV",
                data=csv,
                file_name='water_quality_predictions.csv',
                mime='text/csv',
)
            
            # Filter Results
            st.markdown("### Detailed Results")
            filter_option = st.radio("Show Samples:", ["All", "Only Potable", "Only Non-Potable"], horizontal=True)
            
            if filter_option == "Only Potable":
                display_df = results_df[results_df['Prediction'] == "POTABLE"]
            elif filter_option == "Only Non-Potable":
                display_df = results_df[results_df['Prediction'] == "NOT POTABLE"]
            else:
                display_df = results_df
            
            st.dataframe(
                display_df.style.map(color_pred, subset=['Prediction'])
                .format({"Confidence": "{:.2%}"})
            )

    # 4. Visual Analytics Dashboard
    st.divider()
    
    # Determine which dataset to use for visualization
    if mode == "Batch Prediction" and input_df is not None:
        st.header("📊 Visual Analytics Dashboard (Batch Data)")
        st.info("Visualizing the *Predicted* characteristics of the uploaded/generated batch.")
        viz_df = input_df.copy()
        # Add the 'Potability' column based on predictions for compatibility with plots
        # We need to re-generate predictions if separate from above scope, but we can reuse 'predictions' if in scope?
        # 'predictions' variable is inside the 'if mode == ...' block. 
        # Safer to re-predict or grab from results_df if available, but simplest is to just re-predict or restructure.
        # Let's clean input again to be sure
        viz_X = viz_df[FEATURE_COLUMNS].fillna(0)
        viz_pred = model.predict(viz_X)
        viz_df[TARGET_COLUMN] = viz_pred
    else:
        st.header("📊 Visual Analytics Dashboard (Training Data)")
        viz_df = df

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Distributions", "Correlation", "Scatter", "Pairplot", "Model Performance"])
    
    with tab1:
        st.subheader("Feature Distributions (KDE & Boxplots)")
        selected_feat = st.selectbox("Select Feature to Visualize", FEATURE_COLUMNS)
        
        fig, ax = plt.subplots(1, 2, figsize=(15, 5))
        # Ensure TARGET_COLUMN exists in viz_df (it does for both now)
        sns.histplot(data=viz_df, x=selected_feat, hue=TARGET_COLUMN, kde=True, ax=ax[0], palette="seismic")
        ax[0].set_title(f"Histogram & KDE of {selected_feat}")
        
        sns.boxplot(data=viz_df, x=TARGET_COLUMN, y=selected_feat, hue=TARGET_COLUMN, ax=ax[1], palette="seismic", legend=False)
        ax[1].set_title(f"Boxplot of {selected_feat} by Potability")
        st.pyplot(fig)

    with tab2:
        st.subheader("Correlation Heatmap")
        fig, ax = plt.subplots(figsize=(18, 15))
        corr = viz_df[FEATURE_COLUMNS].corr()
        sns.heatmap(corr, annot=False, cmap='coolwarm', ax=ax)
        st.pyplot(fig)

    with tab3:
        st.subheader("Scatter Plot Analysis")
        c1, c2 = st.columns(2)
        x_axis = c1.selectbox("X Axis", FEATURE_COLUMNS, index=0)
        y_axis = c2.selectbox("Y Axis", FEATURE_COLUMNS, index=1)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.scatterplot(data=viz_df, x=x_axis, y=y_axis, hue=TARGET_COLUMN, palette="seismic", alpha=0.6, ax=ax)
        st.pyplot(fig)

    with tab4:
        st.subheader("Pairplot (First 5 Features)")
        # Limit to 5 to avoid crashing
        fig = sns.pairplot(viz_df[FEATURE_COLUMNS[:5] + [TARGET_COLUMN]], hue=TARGET_COLUMN, palette="seismic")
        st.pyplot(fig)

    with tab5:
        st.subheader("Model Performance Metrics")
        if mode == "Batch Prediction":
             st.info("Performance metrics (Accuracy, ROC, etc.) require ground truth labels, which are not available for the batch. Showing Training Performance below for reference.")
        
        # Always show training performance as reference? Or confuse user? 
        # Let's just keep the static training report or the one calculated on 'train_model' split.
        st.markdown(f"**Current Model Accuracy (Gradient Boosting on Test Set):** `{acc_score:.3f}`")
        
        # Display reported accuracies from user prompt
        st.markdown("### 📌 Benchmark Models (Reported)")
        perf_data = {
            "Model": ["Logistic Regression", "SVM (RBF)", "KNN (k=7)", "Random Forest", "Gradient Boosting"],
            "Accuracy": [0.770, 0.740, 0.640, 0.790, 0.880]
        }
        st.table(pd.DataFrame(perf_data))
        
        col_perf1, col_perf2 = st.columns(2)
        
        with col_perf1:
            st.markdown("#### Confusion Matrix (Test Set)")
            y_pred_test = model.predict(X_test)
            cm = confusion_matrix(y_test, y_pred_test)
            fig, ax = plt.subplots()
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax)
            ax.set_ylabel('Actual')
            ax.set_xlabel('Predicted')
            st.pyplot(fig)
            
        with col_perf2:
            st.markdown("#### ROC Curve (Test Set)")
            y_prob_test = model.predict_proba(X_test)[:, 1]
            fpr, tpr, _ = roc_curve(y_test, y_prob_test)
            roc_auc = auc(fpr, tpr)
            
            fig, ax = plt.subplots()
            ax.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (area = {roc_auc:.2f})')
            ax.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
            ax.set_xlim([0.0, 1.0])
            ax.set_ylim([0.0, 1.05])
            ax.set_xlabel('False Positive Rate')
            ax.set_ylabel('True Positive Rate')
            ax.legend(loc="lower right")
            st.pyplot(fig)
            
        st.markdown("#### Classification Report (Test Set)")
        report = classification_report(y_test, y_pred_test, output_dict=True)
        st.dataframe(pd.DataFrame(report).transpose())

if __name__ == "__main__":
    main()

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
import io
import os
from models import db, User

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'dev-static-secret-key-water-quality-2025'  # Static key for development
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload size

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Feature columns
FEATURE_COLUMNS = [
    'Temperature_C', 'Colour_HU', 'Zinc_mgL', 'Lead_mgL', 'Mercury_mgL', 'Iron_mgL', 
    'Manganese_mgL', 'BOD_mgL', 'COD_mgL', 'Phenols_mgL', 'OilGrease_mgL', 
    'Pesticides_mgL', 'Total_Coliform_CFU', 'Fecal_Coliform_CFU', 'Phytoplankton_count', 
    'Zooplankton_count', 'Alpha_Emitter_pCil', 'Cadmium_mgL', 'Chromium_mgL', 
    'Copper_mgL', 'Nitrate_mgL', 'Odour_Intensity', 'Taste_Intensity', 'Turbidity_NTU', 
    'pH', 'Sulphate_mgL', 'Fluoride_mgL', 'Beta_Emitter_pCil'
]

TARGET_COLUMN = 'Potability'

# Generate synthetic data and train model
def generate_synthetic_data():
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
            data[col] = np.random.uniform(0, 10, n_samples)
    
    df = pd.DataFrame(data)
    df[TARGET_COLUMN] = (
        (df['pH'].between(6.5, 8.5)) & 
        (df['Temperature_C'] < 30) & 
        (df['Turbidity_NTU'] < 5)
    ).astype(int)
    
    # Add noise
    noise_idx = np.random.choice(n_samples, int(n_samples*0.1), replace=False)
    df.loc[noise_idx, TARGET_COLUMN] = 1 - df.loc[noise_idx, TARGET_COLUMN]
    
    return df

# Train model
print("Training model...")
df = generate_synthetic_data()
X = df[FEATURE_COLUMNS].fillna(0)
y = df[TARGET_COLUMN]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42)
model.fit(X_train, y_train)
accuracy = model.score(X_test, y_test)
print(f"Model trained! Accuracy: {accuracy:.3f}")

# Authentication Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required', 'error')
        elif password != confirm_password:
            flash('Passwords do not match', 'error')
        elif len(password) < 6:
            flash('Password must be at least 6 characters', 'error')
        elif User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
        elif User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
        else:
            # Create new user
            new_user = User(username=username, email=email)
            new_user.set_password(password)
            db.session.add(new_user)
            db.session.commit()
            flash('Account created successfully! Please log in.', 'success')
            return redirect(url_for('login'))
    
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# Protected Application Routes

@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/single')
@login_required
def single_analysis():
    return render_template('single_analysis.html', features=FEATURE_COLUMNS)

@app.route('/batch')
@login_required
def batch_analysis():
    return render_template('batch_analysis.html')

@app.route('/predict', methods=['POST'])
@login_required
def predict():
    try:
        # Get form data
        input_data = {}
        for feature in FEATURE_COLUMNS:
            value = request.form.get(feature)
            if value is None or value == '':
                return render_template('result.html', error=f'Missing value for {feature}', result_type='single')
            input_data[feature] = float(value)
        
        # Create DataFrame
        input_df = pd.DataFrame([input_data])
        
        # Make prediction
        prediction = model.predict(input_df)[0]
        probability = model.predict_proba(input_df)[0][1]
        
        result_data = {
            'prediction': 'Potable' if prediction == 1 else 'Not Potable',
            'confidence': float(probability),
            'class': int(prediction),
            'inputs': input_data  # Pass inputs for graph
        }
        
        return render_template('result.html', data=result_data, result_type='single')
    
    except Exception as e:
        return render_template('result.html', error=str(e), result_type='single')

@app.route('/batch_predict', methods=['POST'])
@login_required
def batch_predict():
    try:
        if 'file' not in request.files:
            return render_template('result.html', error='No file uploaded', result_type='batch')
        
        file = request.files['file']
        if file.filename == '':
            return render_template('result.html', error='No file selected', result_type='batch')
        
        if not file.filename.endswith('.csv'):
            return render_template('result.html', error='Only CSV files are allowed', result_type='batch')
        
        # Read CSV
        df = pd.read_csv(io.StringIO(file.stream.read().decode("UTF-8")))
        
        # Check for required columns
        missing_cols = [col for col in FEATURE_COLUMNS if col not in df.columns]
        if missing_cols:
            return render_template('result.html', error=f'Missing columns: {", ".join(missing_cols)}', result_type='batch')
        
        # Make predictions
        X = df[FEATURE_COLUMNS].fillna(0)
        predictions = model.predict(X)
        probabilities = model.predict_proba(X)[:, 1]
        
        # Prepare results
        results = []
        for i, (pred, prob) in enumerate(zip(predictions, probabilities)):
            results.append({
                'row': i + 1,
                'prediction': 'Potable' if pred == 1 else 'Not Potable',
                'confidence': float(prob)
            })
        
        summary = {
            'total': len(predictions),
            'potable': int(sum(predictions)),
            'non_potable': int(len(predictions) - sum(predictions))
        }
        
        batch_data = {'results': results, 'summary': summary}
        
        return render_template('result.html', data=batch_data, result_type='batch')
    
    except Exception as e:
        return render_template('result.html', error=str(e), result_type='batch')

if __name__ == '__main__':
    app.run(debug=True, port=5000)

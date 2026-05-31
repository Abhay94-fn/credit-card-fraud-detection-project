# Credit Card Fraud Detection System - Viva Preparation Guide

## 1. Project Overview (The "Elevator Pitch")
**Project Name**: Credit Card Fraud Detection System
**Objective**: To predict and detect fraudulent credit card transactions in real-time or batch processes using Deep Learning (TensorFlow/Keras) and a modern web dashboard.
**How it works**:
1. The user interacts with the web frontend.
2. The frontend sends the transaction data to the backend API (`backend/`).
3. The API passes the data to pre-trained machine learning models: an Autoencoder (for anomaly detection) and a Classifier (to output Fraud vs. Not Fraud).
4. The prediction is returned and displayed on the dashboard.

## 2. Technology Stack
* **Machine Learning**: TensorFlow/Keras, Scikit-learn, Pandas, NumPy, Imbalanced-learn.
* **Backend**: FastAPI (Python), Uvicorn (server).
* **Frontend**: HTML5, CSS3, JavaScript (Vanilla), Three.js (for 3D visual components).
* **Database**: SQLite / PostgreSQL (configured via SQLAlchemy).

---

## 3. Complete File & Directory Breakdown

### 📁 Root Directory (The Foundation)
* `creditcard.csv`: The Kaggle dataset containing anonymized transaction data.
* `data1.ipynb`: Data Exploration (EDA), data cleaning, scaling, and handling class imbalance.
* `train_model.py` & `train_optimized.py`: Scripts used to train the neural networks and save them.
* `requirements.txt`: Python libraries required to run your project.
* `Procfile`: Configuration file for deploying the application to cloud platforms.

### 📁 `models/` (The Brain of the Project)
* `fraud_autoencoder.h5`: A Deep Learning Autoencoder trained on normal data to flag anomalies.
* `fraud_classifier.h5`: A deep neural network classifier computing fraud probability.
* `model_config.json`: Configuration settings for the models.

### 📁 `backend/` (The API and Logic)
* `main.py`: Entry point of the FastAPI application.
* `config.py`: Stores environment variables and settings.
* `database.py`: Connects backend to the database.
* `models/db_models.py`: Database tables definitions for the ORM.
* `models/schemas.py`: Pydantic schemas to validate data from the frontend.
* `routers/`: The actual API endpoints (`auth.py`, `predict.py`, `batch.py`, `history.py`, etc.).
* `services/`: The core business logic (`ml_service.py` runs predictions, `auth_service.py` handles login).

### 📁 `frontend/` (The User Interface)
* `.html pages`: Screens of the app (`index.html`, `dashboard.html`, `predict.html`, `simulator.html`).
* `css/styles.css`: Website design and layout.
* `js/app.js`: Connects buttons and forms to the FastAPI backend using fetch().
* `js/three-scenes.js`: Uses Three.js to render 3D graphics on your website.

---

## 4. How and Where AI & Deep Learning Are Used

### WHERE (The Files):
* **`train_model.py` and `train_optimized.py`**: Where the AI is built and trained using TensorFlow/Keras.
* **`models/fraud_autoencoder.h5` and `models/fraud_classifier.h5`**: The exported, fully trained Neural Network models.
* **`backend/services/ml_service.py`**: Where AI is applied in real-time (`model.predict()`).
* **`data1.ipynb`**: Where Data Science prep-work (EDA, scaling, balancing) occurred.

### HOW (The Core Concepts):
* **The Autoencoder (Unsupervised Deep Learning):** Learns what "normal" data looks like. If a new transaction has high "reconstruction error", it's flagged as an anomaly.
* **The Classifier Neural Network (Supervised Deep Learning):** Looks at inputs and predicts a probability (0 to 1). If > 0.5, it classifies it as "Fraud".
* **Data Normalization:** Shrinks inputs to a uniform scale (using `StandardScaler`/`MinMaxScaler`) so Neural Networks can mathematically process them correctly.
* **Handling Class Imbalance:** Fraud is rare (~1%). Techniques like SMOTE (Synthetic Minority Over-sampling Technique) generate synthetic cases so the AI can learn what fraud looks like.

---

## 5. Top Viva Questions & Answers

**Q1: How does your fraud detection model work?**
*Answer*: "I used a hybrid deep learning approach. Because the data is imbalanced, we used an Autoencoder for anomaly detection to find unusual transaction patterns. Then, a Classifier network looks at features to output a final probability of fraud."

**Q2: How did you handle the class imbalance in the dataset?**
*Answer*: "Using techniques from `imbalanced-learn`, such as SMOTE to synthetically oversample the minority class (fraud), or using class weighting during neural network training."

**Q3: What is FastAPI and why did you use it?**
*Answer*: "FastAPI is a modern, fast web framework for Python APIs. I chose it because it is significantly faster than Flask, natively supports asynchronous programming, and auto-generates API documentation."

**Q4: Can you explain the flow when I click "Predict"?**
*Answer*: "The user clicks predict -> `app.js` sends a POST request -> FastAPI backend (`routers/predict.py`) catches it -> parses it to `ml_service.py` -> standardizes the data -> feeds to the `.h5` model -> returns probability -> frontend displays it."

**Q5: What are schemas in your backend?**
*Answer*: "Schemas (using Pydantic) ensure data validation. They check incoming API data to guarantee features have the correct data types before the AI model processes them."

**Q6: Why do we have both `db_models.py` and `schemas.py`?**
*Answer*: "`db_models.py` defines database table structures. `schemas.py` defines how the data should be structured when transferred through the API endpoints."
        # FraudGuard AI - Diagram Generation Prompts

This document contains highly detailed, tailored prompts you can give to AI Image Generators (like Midjourney, DALL-E 3, or Claude) or diagramming tools to generate accurate visual representations of your Credit Card Fraud Detection project.

## 1. System Architecture Diagram

**Context:** The system consists of a Frontend UI (HTML/JS/Three.js), a FastAPI backend, a Machine Learning service using TensorFlow/Keras (.h5 models), and a SQL Database via SQLAlchemy.

**Prompt for AI Image Generator (Midjourney / DALL-E 3):**
> A highly professional, modern isometric system architecture diagram for an AI-based Credit Card Fraud Detection system called "FraudGuard AI". 
> The architecture should display the following interconnected components:
> 1. "Client Tier" showing intuitive UI dashboards and mobile screens.
> 2. "API Gateway / Backend" represented as a FastAPI server handling routing and Auth.
> 3. "Machine Learning Engine" showing deep learning nodes, representing TensorFlow/Keras Autoencoder and Classifier models processing transaction arrays in real-time.
> 4. "Database Layer" represented as a cylindrical SQL database storing Admin Accounts and Transaction Logs.
> Use glowing data flow arrows connecting the client to the API, the API branching to the DB and the ML Engine. Use a high-tech minimalist style, isometric vector art, a dark-mode palette with neon blue and green accents. Crisp, clean background.

---

## 2. User Flow Diagram

**Context:** The app has login, dashboard, risk analytics, history, reports, and a live simulator.

**Prompt for AI Image Generator:**
> A sleek UI/UX user journey flowchart diagram for a fraud detection dashboard workspace. The flow should show the following sequential steps connected by elegant arrows in a horizontal or cascading layout:
> [Login / Authentication] -> [Main Dashboard / Analytics Overview] -> branches into three paths:
> Path A: [Submit Live Transaction] -> [AI Risk Assessment] -> [Result: Fraud Alert Triggered or Approved]
> Path B: [Batch Upload via CSV] -> [Asynchronous Processing] -> [Download Fraud Report]
> Path C: [Live Real-Time Simulator] -> [3D Visualization of Transactions].
> Use a modern flowchart style, crisp pill-shaped nodes, glowing gradient lines, dark mode color scheme (navy blue, red for fraud, green for genuine), and clear typographic hierarchy.

---

## 3. Database Schema (Entity-Relationship Diagram)

**Context:** Your database has two primary tables: `User` (for Admin Auth) and `Transaction` (storing ML inputs, risk scores, labels, and reconstruction error).

**Prompt for AI Image Generator:**
> A clean, highly legible Entity-Relationship Database Schema (ERD) diagram for a machine learning fraud detection platform. 
> Display two primary tabular nodes side by side:
> 1. Table: "USERS" (Keys: id, username, hashed_password, role, created_at).
> 2. Table: "TRANSACTIONS" (Keys: id, timestamp, input_features, fraud_probability, risk_score, prediction_label, reconstruction_error, amount, is_flagged, batch_id).
> Use a minimalist software engineering diagram style, flat design, sharp orthogonal lines showing relationships, corporate tech aesthetic, on a clean light gray background.

---

## 💡 Pro-Tip: Mermaid JS Diagrams
Since AI image generators struggle to spell technical text accurately, here is the **exact Mermaid code** you can paste into [Eraser.io](https://www.eraser.io/), [Mermaid Live](https://mermaid.live/), or Notion to get structured diagrams immediately.

### Mermaid - System Architecture
```mermaid
graph TD
    Client[Frontend UI\nHTML/JS/Three.js]
    API[FastAPI Backend\nREST API & Auth]
    ML[ML Service\nTensorFlow/Keras]
    DB[(SQL Database\nSQLAlchemy)]
    AutoEncoder{Fraud Autoencoder\n.h5 Model}
    Classifier{Fraud Classifier\n.h5 Model}

    Client <-->|HTTP/REST| API
    API <-->|SQL Queries| DB
    API -->|Transaction Features| ML
    ML --> AutoEncoder
    ML --> Classifier
    AutoEncoder -.->|Reconstruction Error| ML
    Classifier -.->|Probability Score| ML
    ML -->|Risk Score & Label| API
```

### Mermaid - Database Schema
```mermaid
erDiagram
    USERS {
        int id PK
        string username
        string hashed_password
        string role
        datetime created_at
    }
    
    TRANSACTIONS {
        int id PK
        datetime timestamp
        text input_features
        float fraud_probability
        float risk_score
        string prediction_label
        float confidence
        float reconstruction_error
        float threshold_used
        float amount
        string ip_address
        boolean is_flagged
        float response_time_ms
        string batch_id
    }
    
    USERS ||--o{ TRANSACTIONS : "monitors/audits"
```
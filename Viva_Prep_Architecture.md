# Frontend & Backend Architecture - Viva Guide

## 1. The Backend (FastAPI)
The backend is the engine of your project. It receives data, processes it, talks to the machine learning models, and sends the results back.

### Key Technologies:
* **FastAPI**: The web framework used to build the API. It is one of the fastest Python frameworks available.
* **Uvicorn**: The ASGI (Asynchronous Server Gateway Interface) server that runs the FastAPI app.
* **Pydantic**: Used for data validation (in `schemas.py`). It ensures that if the frontend sends a word instead of a number for a transaction amount, the API kindly rejects the request instead of crashing the server.

### Architecture (Layered Design):
We used a **modular architecture** (Separation of Concerns):
1. **`main.py`**: The entry point. It initializes the app and includes CORS (Cross-Origin Resource Sharing) which allows your frontend to securely talk to the backend.
2. **`routers/` (Controllers)**: These are the API endpoints (URLs). For example, `routers/predict.py` handles the `/predict` URL. Routers *only* handle the web traffic (receiving requests and returning responses).
3. **`services/` (Business Logic)**: The routers pass data to the services. For instance, `ml_service.py` is where the AI actually gets called. This keeps the code clean—web routing and machine learning are separated.
4. **`models/` (Data Structures)**: Contains database models (`db_models.py`) and API schemas (`schemas.py`).

---

## 2. The Frontend (User Interface)
The frontend is what the user interacts with in their browser.

### Key Technologies:
* **HTML/CSS**: Structures and styles the web pages (`index.html`, `predict.html`, `dashboard.html`).
* **Vanilla JavaScript** (`app.js`): Handles the logic on the web page. No heavy frameworks like React were needed, keeping the project lightweight and fast.
* **Fetch API**: Built into JavaScript, this is used in `app.js` to send network requests to your FastAPI backend.
* **Three.js** (`three-scenes.js`): A 3D JavaScript library used to create modern, interactive 3D graphics on the screen to make the project visually impressive.

---

## 3. How They Connect (The Bridge)

The frontend and backend communicate through a **REST API** (Representational State Transfer) using **JSON** (JavaScript Object Notation).

**The Workflow (Step-by-Step):**
1. The user types transaction details into a form on `predict.html` and clicks "Submit".
2. `app.js` intercepts this click. It gathers the numbers from the form and packages them into a JSON object.
3. `app.js` uses `fetch()` to send a **POST request** to `http://localhost:8000/predict` (the backend).
4. FastAPI receives the request at the `routers/predict.py` endpoint.
5. Pydantic validates the JSON payload.
6. The router passes the data to `ml_service.py`.
7. The AI model predicts the outcome (Fraud/Not Fraud).
8. The backend packages the result back into JSON and sends a **200 OK HTTP Response** to the frontend.
9. `app.js` updates the web page text to say "Fraudulent!" or "Safe!" based on the response.

---

## 4. Top Viva Questions for Frontend / Backend

**Q1: What is an API and how does it work in your project?**
*Answer*: "An API (Application Programming Interface) allows two software programs to communicate. In my project, FastAPI acts as the API. It exposes endpoints (URLs) that my frontend calls to send transaction data and receive fraud predictions."

**Q2: Why did you use FastAPI instead of Flask?**
*Answer*: "FastAPI is significantly faster due to ASGI (asynchronous processing). It also automatically handles data validation via Pydantic and automatically generates interactive API documentation (Swagger UI), which made testing the endpoints much easier."

**Q3: Explain the difference between GET and POST requests in your app.**
*Answer*: "I use **GET** requests to retrieve data (like loading user history or dashboard analytics). I use **POST** requests when sending sensitive data (like submitting credit card transaction details to the `/predict` endpoint) because POST data is hidden in the request body, whereas GET data is visible in the URL."

**Q4: What is CORS and why is it important here?**
*Answer*: "CORS stands for Cross-Origin Resource Sharing. Because my frontend (HTML files) might run on a different port or server than my backend API, standard browser security blocks them from talking. We added CORS middleware in FastAPI to explicitly allow the frontend to communicate with the backend."

**Q5: What is the Fetch API in `app.js`?**
*Answer*: "Fetch is a modern browser tool in JavaScript used to make HTTP requests. We use `fetch()` in the frontend to send the transaction JSON data to the Python backend asynchronously without reloading the page."

**Q6: What is the purpose of `schemas.py` vs `services/`?**
*Answer*: "`schemas.py` is the bouncer at the door—it uses Pydantic to ensure all incoming API data is the correct type (like float instead of string) and blocks bad requests. `services/` is the actual worker—it takes the validated data and runs our machine learning code or database queries."
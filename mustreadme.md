# Must Read Me

This file explains how to run the diploma project prototype in its current form.

## What this project does

This diploma project is a prototype chatbot about gender equality, social inclusion, discrimination, bullying, and respectful communication.

Its goal is to let a user ask a question in natural language and get back:

- a grounded answer
- source information
- a confidence value
- basic safety handling for sensitive questions

Unlike a normal chatbot that only generates free text, this prototype is designed to answer based on a local knowledge base so the response can be tied back to actual source content.

## What is runnable

The runnable part of the project is the backend prototype in:

- `thesis_improved/Code/api_endpoints.py`

The frontend files in:

- `thesis_improved/Code/chat_component.js`
- `thesis_improved/Code/chat_api_call.js`

are example integration/demo files for the thesis. They show how the API is called, but they are not a complete standalone frontend project with `package.json`.

## How the prototype works

At a high level, the system works like this:

1. A user sends a question to the backend API.
2. The system checks whether the question contains sensitive or high-risk content.
3. The question is converted into a vector-style representation.
4. The system searches the local knowledge base for the most relevant text chunks.
5. The most relevant chunks are used as context for building the answer.
6. The response is returned together with source information and a confidence score.

In the current prototype, the knowledge base is loaded from:

- `thesis_full_content.txt`

The system is lightweight and uses local Python logic so it can run as a thesis prototype even without a heavy production AI stack.

## Main parts of the system

### 1. API layer

Main file:

- `thesis_improved/Code/api_endpoints.py`

What it does:

- defines the FastAPI application
- exposes the main endpoints such as `/api/chat`, `/api/health`, `/api/feedback`
- stores simple in-memory history and feedback
- coordinates the full answer-generation flow

### 2. Document processing

Main file:

- `thesis_improved/Code/document_pipeline.py`

What it does:

- cleans raw text
- removes extra spacing and formatting noise
- splits long text into chunks
- attaches metadata such as title, source type, URL, and chunk number

Why it matters:

The chatbot does not search one huge block of text. It searches smaller chunks, which makes retrieval more relevant and easier to explain.

### 3. Embedding layer

Main file:

- `thesis_improved/Code/embedding_module.py`

What it does:

- converts text into a numeric representation
- lets the system compare user questions with document chunks

Important note:

The current prototype uses a lightweight local embedding approach based on hashing. This is good for demonstrating the pipeline, even though a stronger final version could later use sentence-transformer or other embedding models.

### 4. Retrieval layer

Main files:

- `thesis_improved/Code/vector_search.py`
- `thesis_improved/Code/hybrid_retrieval.py`

What it does:

- finds the most relevant chunks for a user question
- combines vector similarity with keyword matching
- ranks the most useful source chunks before answer generation

Why it matters:

This is the core of the RAG-style behavior. Instead of answering blindly, the system first retrieves related content from the knowledge base.

### 5. Prompt and answer construction

Main file:

- `thesis_improved/Code/prompt_construction.py`

What it does:

- prepares the context for the answer stage
- formats citations/source entries
- drafts a grounded response from the retrieved chunks

Important note:

In this prototype, the answer builder is lightweight and local. It is written so the architecture can later be connected to a larger language model if needed.

### 6. Sensitive content handling

Main file:

- `thesis_improved/Code/sensitive_detection.py`

What it does:

- checks whether the question may involve risky or sensitive topics
- limits or redirects responses when necessary
- supports safer handling of high-risk cases

Why it matters:

This project deals with social and personal topics, so some questions need more careful behavior than a normal general chatbot.

### 7. Frontend demo files

Main files:

- `thesis_improved/Code/chat_component.js`
- `thesis_improved/Code/chat_api_call.js`

What they do:

- show how the frontend can send a message to the backend
- show how a chat interface can display answers and sources
- act as demonstration code for the thesis

These are not yet a full production frontend project, but they are useful for explaining the intended user interface.

## Main API flow

The most important endpoint is:

- `POST /api/chat`

When this endpoint is called:

1. the request is validated
2. the question is analyzed
3. relevant chunks are retrieved from the local knowledge base
4. an answer is drafted
5. sources and confidence are returned in JSON

This makes `/api/chat` the main demo endpoint for teacher meetings and presentations.

## Requirements

- Python 3.10 or newer
- PowerShell or Command Prompt
- Internet access only for installing Python packages

Recommended Python packages:

- `fastapi`
- `uvicorn`
- `pydantic`
- `beautifulsoup4`

## 1. Open the project folder

```powershell
cd c:\Users\esude\OneDrive\Desktop\bogiegj\thesis_improved\Code
```

## 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Install the required packages

```powershell
pip install fastapi uvicorn pydantic beautifulsoup4
```

## 4. Start the backend API

Run this command from the `thesis_improved/Code` folder:

```powershell
python -m uvicorn api_endpoints:app --reload --host 127.0.0.1 --port 8000
```

If the server starts correctly, the API will be available at:

- `http://127.0.0.1:8000`
- `http://127.0.0.1:8000/docs`

## 5. Test the API quickly

Open a new PowerShell window and run:

```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8000/api/chat" `
  -ContentType "application/json" `
  -Body '{"message":"Хүйсийн тэгш байдал гэж юу вэ?","user_id":"demo-user"}'
```

You should get a JSON response containing:

- `answer`
- `sources`
- `confidence`
- `answer_id`

## 6. Useful endpoints

- `GET /api/health` - checks whether the service is running
- `POST /api/chat` - sends a user question
- `GET /api/history/{user_id}` - returns question history
- `POST /api/feedback` - saves a rating/comment
- `GET /api/sources/{answer_id}` - returns source list for an answer
- `POST /api/admin/sources` - adds a new source document
- `POST /api/admin/reindex` - rebuilds the local retrieval index

## Notes about the current prototype

- The knowledge base currently loads from `thesis_full_content.txt`
- The backend is a lightweight prototype for the thesis, not a production system
- The retrieval pipeline is implemented in local Python modules
- Some modules use fallback logic so the code can still be studied even in a minimal environment
- The answer generation is currently simplified and local, which makes the system easier to run for demo and thesis purposes
- The architecture is modular, so stronger models and storage layers can be added later without redesigning the whole system

## If you only need to demonstrate it for a meeting

The fastest demo path is:

1. Start the API with `uvicorn`
2. Open `http://127.0.0.1:8000/docs`
3. Use the `/api/chat` endpoint
4. Ask one or two sample questions and show that the response includes source information

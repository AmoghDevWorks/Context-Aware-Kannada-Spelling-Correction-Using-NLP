# Backend Server

This directory contains the backend API server built using **FastAPI** and **Uvicorn**.

## Tech Stack
- Python
- FastAPI
- Uvicorn

## Project Structure

```text
server/
├── venv/
├── main.py
└── requirements.txt
```

## Setup and Installation

### 1. Navigate to the backend directory

```bash
cd server
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows CMD:**

```cmd
venv\Scripts\activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Run the Development Server

Start the FastAPI server using Uvicorn:

```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The backend server will be available at:

- **API Base URL:** http://localhost:8000
- **Swagger API Documentation:** http://localhost:8000/docs
- **ReDoc Documentation:** http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check server status |
| GET | `/api/test` | Test API connectivity |

## Notes

- Ensure the virtual environment is activated before installing dependencies or running the server.
- The `--reload` flag automatically restarts the server whenever code changes are detected.
- Do not commit the `venv/` directory to Git.
- Add `venv/` and `__pycache__/` to `.gitignore`.

## Install Dependencies on a New System

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Stop the Server

Press `CTRL + C` in the terminal to stop the server.
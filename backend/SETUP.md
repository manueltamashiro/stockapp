# Backend Setup Instructions

This document provides instructions for setting up the FastAPI backend development environment.

## Prerequisites

- Python 3.11 or higher installed
- pip (Python package installer)

## Setup Steps

### 1. Create Virtual Environment

```bash
cd backend
python -m venv venv
```

### 2. Activate Virtual Environment

**On macOS/Linux:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file and add your actual values:

```bash
cp .env.example .env
```

Then edit `.env` and add your actual ZAI_API_KEY from https://open.bigmodel.cn/

### 5. Verify Installation

Test that all packages are installed correctly:

```bash
python -c "import fastapi; import sqlalchemy; import yfinance; print('All dependencies installed successfully!')"
```

### 6. Initialize Database (Optional - will be created automatically on first run)

```bash
python init_db.py
```

### 7. Run the Development Server

```bash
uvicorn main:app --reload --port 8000
```

The API will be available at: http://localhost:8000
Interactive API docs at: http://localhost:8000/docs

## Dependencies Installed

The following packages are included in `requirements.txt`:

- **fastapi[standard]** - Modern web framework for building APIs
- **uvicorn** - ASGI server for running FastAPI
- **sqlalchemy** - SQL toolkit and ORM (async support)
- **aiosqlite** - Async SQLite driver
- **alembic** - Database migration tool
- **pydantic** - Data validation using Python type annotations
- **pydantic-settings** - Settings management for Pydantic
- **yfinance** - Yahoo! Finance market data downloader
- **zai-sdk** - SDK for GLM 4.7 AI model integration
- **httpx** - Async HTTP client
- **python-multipart** - Multipart form data support

## Troubleshooting

### Python not found
Ensure Python 3.11+ is installed and in your PATH:
```bash
python --version
```

### Permission errors during installation
If you get permission errors, try:
```bash
pip install --user -r requirements.txt
```

### Virtual environment issues
If the virtual environment doesn't activate, delete it and recreate:
```bash
rm -rf venv
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

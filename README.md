# Full-Stack Database Chatbot

A React & FastAPI full-stack application that reads an Excel Data Dictionary and integrates with OpenAI to dynamically answer structural database queries.

## Setup
1. Backend: 
   - `cd backend`
   - `python -m venv venv`
   - `pip install -r requirements.txt`
   - Create a `.env` file with `OPENAI_API_KEY=your_key`
   - Drop your Excel file into the root directory.
   - Run `python ingest_excel.py`
   - Run `python main.py`

2. Frontend:
   - `cd frontend`
   - `npm install`
   - `npm run dev`

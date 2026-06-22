# CodeBreaker Symbols Backend

A FastAPI-based backend system for managing **editable symbols** extracted from a PDF worksheet. Built as part of an AI project backend developer assessment.

## Features

- Extracted 16 high-quality shape images from PDF
- Full CRUD operations on symbols
- **Custom property assignment** (colors, stroke, transform, metadata)
- SVG export support
- AI-ready metadata (`ai_tags`, custom usage notes)
- Swagger UI documentation

## Project Structure

code_breaker_symbols_backend/
├── shapes/                  # 16 extracted PNG images
├── models.py                # Pydantic models
├── storage.py               # JSON-based data layer + seeding
├── main.py                  # FastAPI application
├── requirements.txt
├── README.md
└── symbols_db.json          # Auto-generated database

## How to Run

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
uvicorn main:app --reload
 
#4
open: http://127.0.0.1:8000/docs


API Highlights
Method       Endpoint                           Description
GET       /api/shapes                    List all symbols (with filters)
GET       /api/shapes/{id}                     Get one symbol
PATCH    /api/shapes/{id}/properties         Update custom properties
GET     /api/shapes/{id}/export/svg            Export as SVG
GET    /api/shapes/export/bundle             Get all data as JSON


What Was Built

Proper extraction of shapes from PDF using content-aware cropping
Clean Pydantic models for Symbol and Properties
Persistent storage with automatic seeding of 16 symbols
Full REST API with property update capability
Support for AI-related metadata


Future Improvements (Possible Extensions)

Convert embedded PNGs to pure vector paths
Add user authentication
Connect with vision model for auto-tagging
WebSocket support for real-time collaboration


Author
Ayushman Jha
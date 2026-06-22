# main.py
from fastapi import FastAPI, HTTPException, Query, Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import PlainTextResponse
from typing import Optional, List

from models import (
    SymbolCreate, SymbolUpdate, SymbolPropertiesUpdate
)
from storage import SymbolStorage

app = FastAPI(
    title="CodeBreaker Symbols API",
    description="Backend for managing editable symbols extracted from PDF. Supports custom properties, SVG export, and AI-ready metadata.",
    version="1.0.0"
)

# Serve the extracted shape images
app.mount("/static/shapes", StaticFiles(directory="shapes"), name="shapes")

# Initialize storage (loads or seeds the 16 symbols)
storage = SymbolStorage()


@app.get("/")
async def root():
    return {
        "message": "CodeBreaker Symbols Backend is running",
        "total_symbols": len(storage.symbols),
        "docs": "/docs"
    }


@app.get("/api/shapes", response_model=List[dict])
async def list_symbols(
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search in name/description/tags"),
    limit: int = Query(50, le=100)
):
    """List all symbols with optional filtering"""
    return storage.list_symbols(category=category, search=search, limit=limit)


@app.get("/api/shapes/{symbol_id}", response_model=dict)
async def get_symbol(symbol_id: int = Path(..., ge=1)):
    """Get full details of one symbol"""
    sym = storage.get_symbol(symbol_id)
    if not sym:
        raise HTTPException(status_code=404, detail="Symbol not found")
    return sym


@app.post("/api/shapes", response_model=dict, status_code=201)
async def create_symbol(data: SymbolCreate):
    """Create a new custom symbol"""
    return storage.create_symbol(data)


@app.put("/api/shapes/{symbol_id}", response_model=dict)
async def update_symbol(symbol_id: int, data: SymbolUpdate):
    """Update basic information of a symbol"""
    updated = storage.update_symbol(symbol_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Symbol not found")
    return updated


@app.patch("/api/shapes/{symbol_id}/properties", response_model=dict)
async def update_symbol_properties(symbol_id: int, data: SymbolPropertiesUpdate):
    """
    Update editable properties of a symbol.
    This is the main endpoint for assigning custom properties (colors, transform, metadata, etc.)
    """
    updated = storage.update_properties(symbol_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Symbol not found")
    return updated


@app.delete("/api/shapes/{symbol_id}")
async def delete_symbol(symbol_id: int):
    """Delete a symbol"""
    if storage.delete_symbol(symbol_id):
        return {"message": f"Symbol {symbol_id} deleted successfully"}
    raise HTTPException(status_code=404, detail="Symbol not found")


@app.get("/api/shapes/{symbol_id}/export/svg", response_class=PlainTextResponse)
async def export_svg(symbol_id: int):
    """Export symbol as SVG file"""
    sym = storage.get_symbol(symbol_id)
    if not sym:
        raise HTTPException(status_code=404, detail="Symbol not found")
    
    filename = f"{sym['name'].lower().replace(' ', '_')}.svg"
    return PlainTextResponse(
        content=sym["svg_data"],
        media_type="image/svg+xml",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )


@app.get("/api/shapes/export/bundle")
async def export_bundle():
    """Export all symbols as a bundle (useful for frontend)"""
    return {
        "symbols": storage.get_all_for_bundle(),
        "total": len(storage.symbols),
        "exported_at": storage.get_utc_now().isoformat() if hasattr(storage, "get_utc_now") else None
    }


@app.post("/api/ai/suggest-properties/{symbol_id}")
async def suggest_properties(symbol_id: int):
    """
    Demo AI endpoint.
    In a real project, you can connect this to a vision model or LLM.
    """
    sym = storage.get_symbol(symbol_id)
    if not sym:
        raise HTTPException(status_code=404, detail="Symbol not found")

    suggestions = {
        "recommended_fill": "#0F172A" if sym["category"] in ["vehicle", "character"] else "#1E2937",
        "recommended_stroke_width": 2.0 if sym["category"] == "symbol" else 2.8,
        "suggested_ai_tags": list(set(sym.get("ai_tags", []) + ["editable", "diagram-ready"])),
        "notes": "Consider converting PNG to pure vector paths for production use."
    }
    return {
        "symbol_id": symbol_id,
        "current_properties": sym["properties"],
        "ai_suggestions": suggestions
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "symbols_loaded": len(storage.symbols)}
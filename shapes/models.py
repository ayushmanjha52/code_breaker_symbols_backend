# models.py
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class Transform(BaseModel):
    """Position, scale and rotation for placing the symbol on a canvas"""
    x: float = 0.0
    y: float = 0.0
    scale: float = 1.0
    rotation: float = 0.0   # in degrees


class SymbolProperties(BaseModel):
    """Editable visual and custom properties of a symbol"""
    fill_color: str = "#1F2937"
    stroke_color: str = "#111827"
    stroke_width: float = 2.5
    opacity: float = 1.0
    transform: Transform = Field(default_factory=Transform)
    custom: Dict[str, Any] = Field(default_factory=dict)   # For AI tags, notes, etc.


class SymbolBase(BaseModel):
    """Common fields for a symbol"""
    name: str
    category: str          # vehicle, character, infrastructure, schematic, symbol, technical
    description: str
    ai_tags: List[str] = Field(default_factory=list)


class SymbolCreate(SymbolBase):
    """Used when creating a new symbol"""
    pass


class SymbolUpdate(BaseModel):
    """Used when updating basic info of a symbol"""
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    svg_data: Optional[str] = None


class SymbolPropertiesUpdate(BaseModel):
    """Used when updating visual/custom properties (the main editable part)"""
    fill_color: Optional[str] = None
    stroke_color: Optional[str] = None
    stroke_width: Optional[float] = None
    opacity: Optional[float] = None
    transform: Optional[Transform] = None
    custom: Optional[Dict[str, Any]] = None


class Symbol(SymbolBase):
    """Full symbol model returned by the API"""
    id: int
    image_path: str
    svg_data: str
    properties: SymbolProperties
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
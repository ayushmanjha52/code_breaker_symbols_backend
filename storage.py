# storage.py
import json
import os
import base64
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from models import (
    SymbolProperties, Transform, 
    SymbolCreate, SymbolUpdate, SymbolPropertiesUpdate
)

DB_PATH = "symbols_db.json"
SHAPES_DIR = Path("shapes")

# Metadata for the 16 extracted shapes
DEFAULT_SYMBOLS = {
    1: {"name": "Shape-1", "category": "vehicle", 
        "description": "Classic vintage sedan car side-view outline.", 
        "ai_tags": ["car", "vehicle", "transport", "sedan"]},
    2: {"name": "Shape-2", "category": "vehicle", 
        "description": "Modern hatchback or compact SUV.", 
        "ai_tags": ["car", "suv", "vehicle", "transport"]},
    3: {"name": "Shape-3", "category": "character", 
        "description": "Cute sitting bunny with big ears.", 
        "ai_tags": ["bunny", "rabbit", "animal", "cute"]},
    4: {"name": "Shape-4", "category": "character", 
        "description": "Friendly cartoon ghost waving.", 
        "ai_tags": ["ghost", "cartoon", "character", "cute"]},
    5: {"name": "Shape-5", "category": "infrastructure", 
        "description": "PV-1000 tall cylindrical pressure vessel.", 
        "ai_tags": ["tank", "vessel", "infrastructure"]},
    6: {"name": "Shape-6", "category": "schematic", 
        "description": "Electrical circuit with PIC, PT, PE components.", 
        "ai_tags": ["circuit", "electrical", "schematic"]},
    7: {"name": "Shape-7", "category": "schematic", 
        "description": "HEX-300 technical panel/grid diagram.", 
        "ai_tags": ["hex", "grid", "schematic", "technical"]},
    8: {"name": "Shape-8", "category": "schematic", 
        "description": "Structured technical frame/rack diagram.", 
        "ai_tags": ["frame", "rack", "industrial"]},
    9: {"name": "Shape-9", "category": "symbol", 
        "description": "P-XXX circular gauge/symbol variant 1.", 
        "ai_tags": ["gauge", "valve", "symbol", "circular"]},
    10: {"name": "Shape-10", "category": "symbol", 
         "description": "P-XXX circular gauge/symbol variant 2.", 
         "ai_tags": ["gauge", "symbol", "process"]},
    11: {"name": "Shape-11", "category": "symbol", 
         "description": "P-XXX circular gauge/symbol variant 3.", 
         "ai_tags": ["gauge", "symbol", "measurement"]},
    12: {"name": "Shape-12", "category": "symbol", 
         "description": "P-XXX half-filled circular symbol.", 
         "ai_tags": ["gauge", "symbol", "status"]},
    13: {"name": "Shape-13", "category": "technical", 
         "description": "HEX-500 horizontal cylindrical drum.", 
         "ai_tags": ["hex", "cylinder", "technical"]},
    14: {"name": "Shape-14", "category": "technical", 
         "description": "XV-200 valve/cross symbol variant 1.", 
         "ai_tags": ["valve", "xv-200", "process-control"]},
    15: {"name": "Shape-15", "category": "technical", 
         "description": "XV-200 valve/cross symbol variant 2.", 
         "ai_tags": ["valve", "flow-control"]},
    16: {"name": "Shape-16", "category": "technical", 
         "description": "XV-200 compact valve symbol.", 
         "ai_tags": ["valve", "compact", "symbol"]},
}


def get_utc_now():
    return datetime.now(timezone.utc)


class SymbolStorage:
    def __init__(self):
        self.symbols: Dict[int, dict] = {}
        self._load()

    def _load(self):
        if os.path.exists(DB_PATH):
            with open(DB_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.symbols = {int(k): v for k, v in data.get("symbols", {}).items()}
        else:
            self._seed_initial_data()
            self._save()

    def _save(self):
        data = {
            "symbols": self.symbols,
            "last_updated": get_utc_now().isoformat()
        }
        with open(DB_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)

    def _generate_initial_svg(self, sid: int) -> str:
        """Create SVG with embedded PNG image"""
        img_path = SHAPES_DIR / f"shape_{sid:02d}.png"
        if img_path.exists():
            with open(img_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            data_url = f"data:image/png;base64,{b64}"
        else:
            data_url = ""

        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="1200" viewBox="0 0 800 1200" fill="none">
  <!-- Symbol {sid} - Replace image with vector paths for production -->
  <image href="{data_url}" x="50" y="50" width="700" height="1100" preserveAspectRatio="xMidYMid meet"/>
</svg>'''

    def _seed_initial_data(self):
        print("Seeding 16 symbols from extracted images...")
        for sid in range(1, 17):
            meta = DEFAULT_SYMBOLS.get(sid, {
                "name": f"Shape-{sid}",
                "category": "symbol",
                "description": "Extracted shape",
                "ai_tags": []
            })

            default_props = SymbolProperties(
                fill_color="#1F2937",
                stroke_color="#111827",
                stroke_width=2.5,
                opacity=1.0,
                transform=Transform(),
                custom={
                    "ai_tags": meta["ai_tags"],
                    "suggested_use": "diagram" if sid >= 5 else "icon",
                    "complexity": "high" if sid in [3,4,5] else "medium"
                }
            ).model_dump()

            self.symbols[sid] = {
                "id": sid,
                "name": meta["name"],
                "category": meta["category"],
                "description": meta["description"],
                "ai_tags": meta["ai_tags"],
                "image_path": f"shapes/shape_{sid:02d}.png",
                "svg_data": self._generate_initial_svg(sid),
                "properties": default_props,
                "created_at": get_utc_now().isoformat(),
                "updated_at": get_utc_now().isoformat(),
            }

    # ==================== CRUD Methods ====================

    def list_symbols(self, category: Optional[str] = None, search: Optional[str] = None, limit: int = 50) -> List[dict]:
        results = list(self.symbols.values())
        if category:
            results = [s for s in results if s["category"].lower() == category.lower()]
        if search:
            q = search.lower()
            results = [s for s in results if q in s["name"].lower() or 
                       q in s["description"].lower() or 
                       any(q in t.lower() for t in s.get("ai_tags", []))]
        return results[:limit]

    def get_symbol(self, symbol_id: int) -> Optional[dict]:
        return self.symbols.get(symbol_id)

    def create_symbol(self, data: SymbolCreate) -> dict:
        new_id = max(self.symbols.keys(), default=0) + 1
        now = get_utc_now().isoformat()

        new_sym = {
            "id": new_id,
            "name": data.name,
            "category": data.category,
            "description": data.description,
            "ai_tags": data.ai_tags,
            "image_path": f"shapes/custom_{new_id}.png",
            "svg_data": "<svg></svg>",
            "properties": SymbolProperties().model_dump(),
            "created_at": now,
            "updated_at": now,
        }
        self.symbols[new_id] = new_sym
        self._save()
        return new_sym

    def update_symbol(self, symbol_id: int, data: SymbolUpdate) -> Optional[dict]:
        if symbol_id not in self.symbols:
            return None
        sym = self.symbols[symbol_id]

        if data.name is not None:
            sym["name"] = data.name
        if data.category is not None:
            sym["category"] = data.category
        if data.description is not None:
            sym["description"] = data.description
        if data.svg_data is not None:
            sym["svg_data"] = data.svg_data

        sym["updated_at"] = get_utc_now().isoformat()
        self._save()
        return sym

    def update_properties(self, symbol_id: int, data: SymbolPropertiesUpdate) -> Optional[dict]:
        if symbol_id not in self.symbols:
            return None
        sym = self.symbols[symbol_id]
        props = sym["properties"]

        if data.fill_color is not None:
            props["fill_color"] = data.fill_color
        if data.stroke_color is not None:
            props["stroke_color"] = data.stroke_color
        if data.stroke_width is not None:
            props["stroke_width"] = data.stroke_width
        if data.opacity is not None:
            props["opacity"] = data.opacity
        if data.transform is not None:
            props["transform"] = data.transform.model_dump()
        if data.custom is not None:
            props["custom"].update(data.custom)

        sym["updated_at"] = get_utc_now().isoformat()
        self._save()
        return sym

    def delete_symbol(self, symbol_id: int) -> bool:
        if symbol_id in self.symbols:
            del self.symbols[symbol_id]
            self._save()
            return True
        return False

    def get_all_for_bundle(self) -> List[dict]:
        return list(self.symbols.values())
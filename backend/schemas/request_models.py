from pydantic import BaseModel
from typing import List, Optional

class RecommendRequest(BaseModel):
    product_type: Optional[str] = None  # Cleanser, Moisturizer, etc.
    skin_type: Optional[str] = None     # Dry, Oily, Normal, Combination, Sensitive
    concerns: Optional[List[str]] = None  # Acne, Dry patches, Oiliness, Redness, Dullness
    budget: Optional[str] = None          # <10, 10-30, 30-50, 50+
    brand: Optional[str] = None           # specific brand or "No preference"
    ingredient_prefs: Optional[List[str]] = None  # fragrance-free, paraben-free, vegan, etc.
    product_name: Optional[str] = None    # specific product to search (optional)
    priority: Optional[str] = None        # Hydration, Anti-aging, Oil control, Brightening, Sensitive friendly
    top_k: int = 10
    model_type: str = "hybrid"

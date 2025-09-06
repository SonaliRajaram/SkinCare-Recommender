import os
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Optional
from backend.schemas.request_models import RecommendRequest
import joblib

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Data
META_PATH = os.path.join(BASE_DIR, "models", "products_meta.csv")
EMB_PATH = os.path.join(BASE_DIR, "models", "sbert_product_embeddings.npy")
TFIDF_PATH = os.path.join(BASE_DIR, "models", "tfidf.pkl")

meta_df = pd.read_csv(META_PATH)
# Ensure ingredients_clean exists
if "ingredients_clean" not in meta_df.columns:
    meta_df["ingredients_clean"] = meta_df["Ingredients"].fillna("").astype(str).str.lower()

# Try load embeddings; if shape mismatch, we'll align on product_id
try:
    sbert_embeddings = np.load(EMB_PATH)
    # Align rows: keep only rows where product_id < len(emb)
    if "product_id" in meta_df.columns:
        valid = meta_df["product_id"] < sbert_embeddings.shape[0]
        meta_df_sbert = meta_df[valid].reset_index(drop=True)
        sbert_embeddings = sbert_embeddings[meta_df_sbert["product_id"].values]
    else:
        # fallback: trim to smallest length
        min_len = min(len(meta_df), len(sbert_embeddings))
        meta_df_sbert = meta_df.iloc[:min_len].reset_index(drop=True)
        sbert_embeddings = sbert_embeddings[:min_len]
except Exception:
    sbert_embeddings = None
    meta_df_sbert = None

# Load TF-IDF vectorizer for text similarity
try:
    tfidf = joblib.load(TFIDF_PATH)
    tfidf_matrix = tfidf.transform(meta_df["ingredients_clean"].fillna(""))
except Exception:
    tfidf = None
    tfidf_matrix = None

# Simple mappings
PRICE_BUCKETS = {
    "Less than $10": (0, 10),
    "$10 – $30": (10, 30),
    "$10 – $30": (10, 30),  # handle en-dash vs hyphen
    "$10 - $30": (10, 30),
    "$30 – $50": (30, 50),
    "$30 - $50": (30, 50),
    "$50+": (50, 1e9),
}

CONCERN_TO_KEYWORDS = {
    "Acne / Breakouts": ["salicylic", "bha", "niacinamide", "sulfur", "zinc", "azelaic"],
    "Dry patches": ["ceramide", "hyaluronic", "glycerin", "squalane", "panthenol"],
    "Oiliness / Shine": ["niacinamide", "zinc", "clay", "salicylic"],
    "Redness / Sensitivity": ["allantoin", "centella", "cica", "aloe", "panthenol"],
    "Dullness / Uneven tone": ["vitamin c", "ascorbic", "aha", "lactic", "glycolic", "niacinamide"],
}

PRIORITY_TO_KEYWORDS = {
    "Hydration / Moisturization": ["hyaluronic", "glycerin", "squalane", "ceramide"],
    "Anti-aging / Wrinkle reduction": ["retinol", "peptide", "collagen", "bakuchiol"],
    "Oil control / Matte finish": ["niacinamide", "zinc", "salicylic"],
    "Brightening / Even skin tone": ["vitamin c", "ascorbic", "niacinamide", "arbutin"],
    "Sensitive skin friendly": ["centella", "cica", "allantoin", "aloe", "madecassoside"],
}

PREFS_TO_EXCLUDES = {
    "Fragrance-free": ["fragrance", "parfum", "perfume"],
    "Paraben-free": ["paraben"],
    "Vegan / Natural": [],  # cannot reliably detect; leave neutral
    "No preference": [],
}

def _make_query_text(req: RecommendRequest) -> str:
    parts: List[str] = []
    if req.product_type: parts.append(req.product_type)
    if req.skin_type: parts.append(req.skin_type)
    if req.concerns:
        parts.extend(req.concerns)
        # also add mapped keywords
        for c in req.concerns:
            parts.extend(CONCERN_TO_KEYWORDS.get(c, []))
    if req.priority:
        parts.append(req.priority)
        parts.extend(PRIORITY_TO_KEYWORDS.get(req.priority, []))
    if req.ingredient_prefs:
        parts.extend(req.ingredient_prefs)
    if req.product_name:
        parts.append(req.product_name)
    return " ".join(parts).lower()

def _skin_score(row, skin_type: Optional[str]) -> float:
    if not skin_type: 
        return 0.5  # neutral
    # The dataset has binary columns for skin types
    col_map = {
        "Dry": "Dry",
        "Oily": "Oily",
        "Normal": "Normal",
        "Combination": "Combination",
        "Sensitive": "Sensitive",
    }
    col = col_map.get(skin_type)
    if col and col in row:
        try:
            return float(row[col])
        except Exception:
            return 0.5
    return 0.5

def _apply_filters(df: pd.DataFrame, req: RecommendRequest) -> pd.DataFrame:
    out = df.copy()
    # Product type
    if req.product_type:
        out = out[out["Label"].str.contains(req.product_type, case=False, na=False)]
    # Brand
    if req.brand and req.brand.lower() != "no preference":
        out = out[out["Brand"].str.lower() == req.brand.lower()]
    # Budget
    if req.budget and req.budget in PRICE_BUCKETS:
        lo, hi = PRICE_BUCKETS[req.budget]
        out = out[(out["Price"] >= lo) & (out["Price"] <= hi)]
    # Ingredient preferences (exclude)
    if req.ingredient_prefs:
        for pref in req.ingredient_prefs:
            excludes = PREFS_TO_EXCLUDES.get(pref, [])
            for token in excludes:
                out = out[~out["ingredients_clean"].str.contains(token, na=False)]
    # Specific product name
    if req.product_name:
        df["__name_boost__"] = df["Name"].str.contains(req.product_name, case=False, na=False).astype(float)
    else:
        df["__name_boost__"] = 0.0

    return out

def recommend_products(req: RecommendRequest):
    # 1) Filter space
    df = _apply_filters(meta_df, req)
    if df.empty:
        # fall back to entire catalog of same product type or everything
        df = meta_df.copy()

    # 2) Build text similarity (TF-IDF based)
    text_sim = np.zeros(len(df))
    if tfidf is not None and tfidf_matrix is not None:
        query = _make_query_text(req)
        q_vec = tfidf.transform([query])
        # select rows by index
        sel = tfidf_matrix[df.index]
        sims = cosine_similarity(q_vec, sel).ravel()
        text_sim = sims

    # 3) Skin suitability score
    skin_scores = df.apply(lambda r: _skin_score(r, req.skin_type), axis=1).values

    # 4) Concern keyword presence bonus
    keyword_bonus = np.zeros(len(df))
    if req.concerns:
        kw = []
        for c in req.concerns:
            kw.extend(CONCERN_TO_KEYWORDS.get(c, []))
        if kw:
            pat = "|".join([pd.regex.escape(k) if hasattr(pd, "regex") else k for k in kw])
            contains = df["ingredients_clean"].str.contains("|".join(kw), na=False)
            keyword_bonus = contains.astype(float).values * 0.2  # small bump

    # 5) Priority bonus
    priority_bonus = np.zeros(len(df))
    if req.priority:
        kw = PRIORITY_TO_KEYWORDS.get(req.priority, [])
        if kw:
            contains = df["ingredients_clean"].str.contains("|".join(kw), na=False)
            priority_bonus = contains.astype(float).values * 0.2

    # 6) Popularity (use inverse Rank if available)
    pop = None
    if "Rank" in df.columns:
        # lower rank number == more popular
        r = df["Rank"].replace(0, np.nan)
        pop = (1 / r).fillna(0).values
        # normalize
        if pop.max() > 0:
            pop = (pop - pop.min()) / (pop.max() - pop.min() + 1e-8)
    else:
        pop = np.zeros(len(df))

    # 7) Name boost
    if "__name_boost__" in df.columns:
        name_boost = df["__name_boost__"].values * 0.3
    else:
        # fallback: no product name match
        name_boost = np.zeros(len(df))


    # 8) Combine scores
    # Normalize text_sim and skin_scores
    def norm(x):
        x = np.asarray(x, dtype=float)
        if np.all(x == x[0]):
            return np.zeros_like(x)
        return (x - x.min()) / (x.max() - x.min() + 1e-8)

    score = 0.55 * norm(text_sim) + 0.25 * norm(skin_scores) + 0.15 * norm(pop) + keyword_bonus + priority_bonus + name_boost

    top_k = max(1, min(req.top_k, 20))
    top_idx = np.argsort(-score)[:top_k]
    recs = df.iloc[top_idx].copy()
    recs["score"] = score[top_idx]

    cols = ["product_id", "Name", "Brand", "Label", "Price", "Rank", "score"]
    cols = [c for c in cols if c in recs.columns]
    return recs[cols].to_dict(orient="records")

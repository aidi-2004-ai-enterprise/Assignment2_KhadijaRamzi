# model_state.py

# Import Libraries
from __future__ import annotations

import os
from typing import Optional, List

import joblib
import xgboost as xgb
from fastapi import HTTPException


class ModelState:
    
    def __init__(self) -> None:
        self.model: Optional[xgb.XGBClassifier] = None
        self.label_encoder = None
        self.feature_columns: List[str] = []

    @property
    def ready(self) -> bool:
        return (
            self.model is not None
            and self.label_encoder is not None
            and isinstance(self.feature_columns, list)
            and len(self.feature_columns) > 0
        )

    def load_artifacts(self, model_path: str, encoder_path: str, columns_path: str) -> None:
        
        # Ensure files exist
        for p in (model_path, encoder_path, columns_path):
            if not os.path.exists(p):
                raise FileNotFoundError(f"Artifact missing: {p}")

        model = xgb.XGBClassifier()
        model.load_model(model_path)
        self.model = model
        self.label_encoder = joblib.load(encoder_path)
        self.feature_columns = joblib.load(columns_path)

    def get_model(self) -> xgb.XGBClassifier:
        if self.model is None:
            raise HTTPException(status_code=503, detail="Model not loaded")
        return self.model

    def get_label_encoder(self):
        if self.label_encoder is None:
            raise HTTPException(status_code=503, detail="Label encoder not loaded")
        return self.label_encoder

    def get_feature_columns(self) -> List[str]:
        if not self.feature_columns:
            raise HTTPException(status_code=503, detail="Feature columns not loaded")
        return self.feature_columns

# main.py

import os, logging, tempfile
import pandas as pd
from fastapi import FastAPI, HTTPException

from app.core.schemas import PenguinFeatures
from app.core.model_state import ModelState

# GCS client
try:
    from google.cloud import storage
except ImportError:
    storage = None

# Paths for local fallback (dev)
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MODEL_PATH = os.path.join(DATA_DIR, "model.json")
ENCODER_PATH = os.path.join(DATA_DIR, "label_encoder.pkl")
COLUMNS_PATH = os.path.join(DATA_DIR, "columns.pkl")

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(filename)s:%(lineno)d - %(message)s",
)
logger = logging.getLogger("penguin-api")

app = FastAPI(title="Penguin API")
model_state = ModelState()

def _download_artifacts_from_gcs(tmpdir: str) -> tuple[str, str, str]:
    """Download model/encoder/columns from GCS into tmpdir and return local paths."""
    if storage is None:
        raise RuntimeError("google-cloud-storage not installed in image")

    bucket = os.getenv("GCS_BUCKET_NAME")
    model_blob = os.getenv("GCS_BLOB_NAME", "model.json")
    enc_blob   = os.getenv("GCS_ENCODER_BLOB", "label_encoder.pkl")
    cols_blob  = os.getenv("GCS_COLUMNS_BLOB", "columns.pkl")
    if not bucket:
        raise RuntimeError("GCS_BUCKET_NAME not set")

    client = storage.Client()
    b = client.bucket(bucket)

    def _dl(blob_name: str, local_name: str) -> str:
        p = os.path.join(tmpdir, local_name)
        b.blob(blob_name).download_to_filename(p)
        return p

    m = _dl(model_blob, "model.json")
    e = _dl(enc_blob, "label_encoder.pkl")
    c = _dl(cols_blob, "columns.pkl")
    return m, e, c

@app.on_event("startup") 
def on_startup():
    """Load artifacts from GCS if configured; otherwise local files."""
    try:
        if os.getenv("GCS_BUCKET_NAME"):
            with tempfile.TemporaryDirectory() as td:
                m, e, c = _download_artifacts_from_gcs(td)
                model_state.load_artifacts(m, e, c)
        else:
            model_state.load_artifacts(MODEL_PATH, ENCODER_PATH, COLUMNS_PATH)
        logger.info("Artifacts loaded. Service ready.")
    except Exception as e:
        logger.exception("Startup failed: %s", e)

def preprocess_features(features: PenguinFeatures, feature_columns: list[str]) -> pd.DataFrame:
    df = pd.DataFrame([features.model_dump()])
    df = pd.get_dummies(df, columns=["sex", "island"])
    for col in feature_columns:
        if col not in df.columns:
            df[col] = 0
    return df[feature_columns].astype(float)

@app.get("/")
def root():
    return {"message": "Penguin Predictor API is running."}

@app.get("/health")
def health():
    return {"status": "ok" if model_state.ready else "not_ready"}

@app.post("/predict")
def predict(features: PenguinFeatures):
    if not model_state.ready:
        raise HTTPException(status_code=503, detail="Model not loaded yet.")
    X = preprocess_features(features, model_state.get_feature_columns()).values
    pred = model_state.get_model().predict(X)
    species = model_state.get_label_encoder().inverse_transform(pred)[0]
    return {"prediction": species}

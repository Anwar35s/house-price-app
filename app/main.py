from fastapi import FastAPI
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pathlib import Path
import joblib
import numpy as np
from app.schemas import HouseFeatures

BASE_DIR = Path(__file__).resolve().parent.parent
model = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    model = joblib.load(BASE_DIR / "model.joblib")
    yield

app = FastAPI(title="California House Price API", version="2.0", lifespan=lifespan)

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "app" / "static" / "index.html")

@app.get("/health")
def health():
    return {"status": "healthy", "model_loaded": model is not None}

@app.post("/predict")
def predict(data: HouseFeatures):
    features = np.array([[data.med_inc, data.house_age, data.ave_rooms,
        data.ave_bedrms, data.population, data.ave_occup, data.latitude, data.longitude]])
    return {"predicted_price": round(float(model.predict(features)[0]) * 100000, 2)}

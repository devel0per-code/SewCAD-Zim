from fastapi import FastAPI, HTTPException
from bodice import Measurements
from blocks import STYLES, generate

app = FastAPI(title="SewCAD Pattern Engine")

@app.post("/generate")
def make(m: Measurements, style: str = "Bodice"):
    if style not in STYLES:
        raise HTTPException(404, "Unknown style")
    return {"pieces": generate(m, style)}

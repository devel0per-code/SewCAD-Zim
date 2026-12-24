from fastapi import FastAPI
from bodice import Measurements, generate

app = FastAPI(title="SewCAD Pattern Engine")

@app.post("/generate-bodice")
def generate_bodice(m: Measurements):
    return {"pieces": generate(m)}

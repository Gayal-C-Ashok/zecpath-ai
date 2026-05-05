from fastapi import FastAPI
from utils.logger import logger

app = FastAPI(title="Zecpath AI")

@app.get("/health")
def health_check():
    logger.info("Health endpoint called")
    return {"status": "ok"}

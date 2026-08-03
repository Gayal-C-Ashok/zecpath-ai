from fastapi import FastAPI
from utils.logger import logger

app = FastAPI(title="Zecpath AI")


@app.get("/health")
def health_check():
    logger.info("Health endpoint called")
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

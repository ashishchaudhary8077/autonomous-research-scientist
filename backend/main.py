from fastapi import FastAPI
from dotenv import load_dotenv
from .api.routes import router
from .db import upgrade_db

# Load environment variables from .env file
load_dotenv()

# Run migrations before initializing the app
upgrade_db()

app = FastAPI(title="Autonomous Research Scientist API")

app.include_router(router, prefix="/api/v1")

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

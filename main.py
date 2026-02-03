# Suppress unnecessary warnings from dependencies
import warnings
warnings.filterwarnings("ignore", message="flaml.automl is not available")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings

app = FastAPI(title=settings.APP_NAME, version=settings.VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Welcome to ARENA Debate Platform"}

from api import routes
app.include_router(routes.router)

if __name__ == "__main__":
    import uvicorn
    # Set reload=True for development, False for production
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

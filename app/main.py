from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.routers import auth, samples, collections, delays, hospitals

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title=settings.project_name,
    description="Sample Tracking API for managing biological sample logistics between hospitals and labs",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(samples.router, prefix=settings.api_v1_prefix)
app.include_router(collections.router, prefix=settings.api_v1_prefix)
app.include_router(delays.router, prefix=settings.api_v1_prefix)
app.include_router(hospitals.router, prefix=settings.api_v1_prefix)


@app.get("/")
async def root():
    return {
        "message": "Sample Tracking API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Sample Tracking API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 
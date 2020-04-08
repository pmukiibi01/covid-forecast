"""
COVID-19 Integrated Surveillance, Forecasting, and Response System
FastAPI main application
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from contextlib import asynccontextmanager
import logging

from .database import get_db, init_db
from .routers import surveillance, forecasting, response, health
from .config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("Starting COVID-19 Surveillance System...")
    await init_db()
    logger.info("Database initialized successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down COVID-19 Surveillance System...")

# Create FastAPI application
app = FastAPI(
    title="COVID-19 Integrated Surveillance, Forecasting, and Response System",
    description="A comprehensive system for COVID-19 surveillance, forecasting, and response coordination in Uganda",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(surveillance.router, prefix="/api/v1/surveillance", tags=["surveillance"])
app.include_router(forecasting.router, prefix="/api/v1/forecasting", tags=["forecasting"])
app.include_router(response.router, prefix="/api/v1/response", tags=["response"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "COVID-19 Integrated Surveillance, Forecasting, and Response System",
        "version": "1.0.0",
        "status": "operational"
    }

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error", "detail": str(exc)}
    )

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
#!/usr/bin/env python3
"""
Sample Tracking API Startup Script
Run this script to start the FastAPI application.
"""

import uvicorn
from app.main import app

if __name__ == "__main__":
    print("🚀 Starting Sample Tracking API...")
    print("📚 API Documentation will be available at:")
    print("   - Swagger UI: http://localhost:8000/docs")
    print("   - ReDoc: http://localhost:8000/redoc")
    print("🔧 Health Check: http://localhost:8000/health")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 
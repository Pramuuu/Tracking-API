#!/usr/bin/env python3
"""
Simple test to verify the application can start
"""

import uvicorn
from app.main import app

if __name__ == "__main__":
    print("🚀 Starting Sample Tracking API with SQLite...")
    print("📚 API Documentation will be available at:")
    print("   - Swagger UI: http://localhost:8000/docs")
    print("   - ReDoc: http://localhost:8000/redoc")
    print("🔧 Health Check: http://localhost:8000/health")
    print("=" * 50)
    
    try:
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=8000,
            reload=False,
            log_level="info"
        )
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        print("Trying alternative approach...")
        
        # Try without reload
        uvicorn.run(
            "app.main:app",
            host="127.0.0.1",
            port=8000,
            reload=False
        ) 
"""
ClearEMI - Platform Runner
Starts FastAPI backend server on http://127.0.0.1:8000
"""

import os
import sys
import uvicorn

if __name__ == "__main__":
    backend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
    sys.path.insert(0, backend_path)
    
    print("=================================================================")
    print("  ClearEMI - Every Rupee Explained. No Financial Surprises.     ")
    print("  Backend API starting on http://127.0.0.1:8000                  ")
    print("  Interactive Swagger Docs: http://127.0.0.1:8000/docs           ")
    print("=================================================================")
    
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

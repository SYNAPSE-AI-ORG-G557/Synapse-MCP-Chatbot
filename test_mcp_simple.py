#!/usr/bin/env python3
"""
Simple test to check MCP server startup
"""
import asyncio
import json
import logging
import os
import sys
from typing import Dict, List, Optional, Any
from fastapi import FastAPI
import uvicorn

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Simple MCP Test", version="1.0.0")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "simple_mcp_test",
        "version": "1.0.0"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Simple MCP Test Server",
        "status": "running"
    }

if __name__ == "__main__":
    print("🚀 Starting Simple MCP Test Server")
    print("📡 Server will be available at: http://localhost:8016")
    
    uvicorn.run(
        "test_mcp_simple:app",
        host="0.0.0.0",
        port=8016,
        reload=False,
        log_level="info"
    )

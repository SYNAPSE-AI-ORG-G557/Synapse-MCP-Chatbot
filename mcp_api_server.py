#!/usr/bin/env python3
"""
MCP API Server for Synapse Frontend Integration
This server runs MCP servers locally and provides an API for the frontend to use tools.
Includes YouTube automation functionality.
"""

import asyncio
import json
import logging
import os
import re
import sys
from typing import Dict, List, Optional, Any
from enum import Enum
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Import from main.py
from main import Configuration, LLMProvider, MultiLLMClient, Server, ChatSession
from scheduler_service import initialize_scheduler, get_scheduler, shutdown_scheduler

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Global variables for MCP session
mcp_session: Optional[ChatSession] = None
initialized = False

class QueryRequest(BaseModel):
    query: str
    user_id: str

class QueryResponse(BaseModel):
    response: str
    success: bool
    error: Optional[str] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await startup_event()
    yield
    # Shutdown
    await shutdown_event()

# FastAPI app
app = FastAPI(title="MCP API Server", version="1.0.0", lifespan=lifespan)

# CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4173", "http://localhost:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def startup_event():
    """Initialize MCP servers on startup."""
    global mcp_session, initialized
    
    try:
        logging.info("🚀 Starting MCP API Server...")
        
        # Load configuration
        config = Configuration()
        
        # Initialize LLM client
        llm_client = MultiLLMClient(config)
        
        # Load servers configuration
        with open('servers_config.json', 'r') as f:
            servers_config = json.load(f).get("mcpServers", {})
        
        # Initialize MCP servers
        servers = []
        logging.info("🔌 Initializing MCP servers...")
        
        for server_name, server_params in servers_config.items():
            command = server_params["command"]
            args = server_params.get("args", [])
            env = server_params.get("env", {})
            
            # Inject Notion token if available
            if server_name == "notionApi" and config.notion_token:
                env["NOTION_TOKEN"] = config.notion_token
                logging.info("Injected NOTION_TOKEN into notionApi server environment.")
            
            logging.info(f"Starting MCP server: {server_name} with command: {command} {args}")
            try:
                # Create config dictionary for Server constructor
                server_config = {
                    "command": command,
                    "args": args,
                    "env": env
                }
                server = Server(server_name, server_config)
                servers.append(server)
                logging.info(f"MCP server '{server_name}' created successfully.")
            except Exception as e:
                logging.error(f"Failed to create MCP server '{server_name}': {e}")
        
        # Initialize servers
        initialized_servers = 0
        for server in servers:
            try:
                await server.initialize()
                initialized_servers += 1
                logging.info(f"✓ Server '{server.name}' initialized")
            except Exception as e:
                logging.error(f"✗ Failed to initialize server '{server.name}': {e}")
        
        if initialized_servers == 0:
            logging.warning("⚠ No MCP servers were initialized. Continuing without tools...")
        
        # Create chat session
        mcp_session = ChatSession(servers, llm_client)
        
        # Load tools
        logging.info("🔧 Loading tools...")
        all_tools = []
        for server in servers:
            if server.session:
                try:
                    tools = await server.list_tools()
                    all_tools.extend(tools)
                    logging.info(f"✓ Loaded {len(tools)} tools from '{server.name}'")
                except Exception as e:
                    logging.warning(f"✗ Could not load tools from '{server.name}': {e}")
        
        logging.info(f"📦 Total tools available: {len(all_tools)}")
        # Attach loaded tools to the chat session for better prompting
        try:
            mcp_session.all_tools = all_tools
            mcp_session.tools_loaded = len(all_tools) > 0
        except Exception:
            pass
        
        # Set Groq as primary provider
        if LLMProvider.GROQ in llm_client.available_providers:
            llm_client.current_provider = LLMProvider.GROQ
            logging.info("🎯 Set Groq as primary LLM provider")
        elif LLMProvider.GEMINI in llm_client.available_providers:
            llm_client.current_provider = LLMProvider.GEMINI
            logging.info("🎯 Set Gemini as primary LLM provider")
        
        # Initialize scheduler
        try:
            await initialize_scheduler()
            logging.info("✓ Scheduler initialized")
        except Exception as e:
            logging.warning(f"⚠ Scheduler initialization failed: {e}")
        
        initialized = True
        logging.info("🎉 MCP API Server startup completed successfully!")
        
    except Exception as e:
        logging.error(f"❌ Failed to start MCP API Server: {e}")
        raise

async def shutdown_event():
    """Cleanup on shutdown."""
    global mcp_session, initialized
    
    try:
        logging.info("🛑 Shutting down MCP API Server...")
        
        if mcp_session:
            await mcp_session.cleanup_servers()
            logging.info("✓ MCP session cleaned up")
        
        # Shutdown scheduler
        try:
            await shutdown_scheduler()
            logging.info("✓ Scheduler shutdown")
        except Exception as e:
            logging.warning(f"⚠ Scheduler shutdown failed: {e}")
        
        initialized = False
        logging.info("✅ MCP API Server shutdown completed")
        
    except Exception as e:
        logging.error(f"❌ Error during shutdown: {e}")

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "MCP API Server is running",
        "status": "active",
        "initialized": initialized,
        "tools_available": len(mcp_session.all_tools) if mcp_session else 0
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "initialized": initialized,
        "mcp_session_active": mcp_session is not None,
        "tools_loaded": mcp_session.tools_loaded if mcp_session else False
    }

@app.get("/tools")
async def list_tools():
    """List all available tools."""
    if not mcp_session:
        raise HTTPException(status_code=503, detail="MCP session not initialized")
    
    try:
        tools_info = []
        for tool in mcp_session.all_tools:
            tools_info.append({
                "name": tool.name,
                "description": tool.description,
                "input_schema": getattr(tool, 'inputSchema', getattr(tool, 'input_schema', {}))
            })
        
        return {
            "tools": tools_info,
            "count": len(tools_info)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list tools: {str(e)}")

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a user query using MCP tools and LLM."""
    if not mcp_session:
        raise HTTPException(status_code=503, detail="MCP session not initialized")
    
    try:
        logging.info(f"📝 Processing query: {request.query}")
        
        # Check for YouTube automation requests
        query_lower = request.query.lower()
        if any(keyword in query_lower for keyword in ["youtube", "play", "open youtube", "search youtube"]):
            logging.info("🎬 YouTube automation request detected")
            
            # Extract the search query
            youtube_query = extract_youtube_query(request.query)
            if youtube_query:
                logging.info(f"🎯 YouTube query extracted: '{youtube_query}'")
                
                # Use the comprehensive YouTube automation
                try:
                    success = await mcp_session._comprehensive_youtube_automation(youtube_query)
                    if success:
                        return QueryResponse(
                            response=f"✅ YouTube automation completed successfully! Playing: '{youtube_query}'",
                            success=True
                        )
                    else:
                        return QueryResponse(
                            response=f"❌ YouTube automation failed for: '{youtube_query}'",
                            success=False,
                            error="YouTube automation failed"
                        )
                except Exception as e:
                    logging.error(f"YouTube automation error: {e}")
                    return QueryResponse(
                        response=f"❌ YouTube automation error: {str(e)}",
                        success=False,
                        error=str(e)
                    )
        
        # Process regular query
        response = await mcp_session.process_message(request.query)
        
        return QueryResponse(
            response=response,
            success=True
        )
        
    except Exception as e:
        logging.error(f"❌ Query processing failed: {e}")
        return QueryResponse(
            response=f"Error processing query: {str(e)}",
            success=False,
            error=str(e)
        )

def extract_youtube_query(query: str) -> Optional[str]:
    """Extract YouTube search query from user input."""
    query_lower = query.lower()
    
    # Patterns for YouTube queries
    patterns = [
        r"play\s+(.+?)\s+on\s+youtube",
        r"open\s+youtube\s+and\s+play\s+(.+)",
        r"youtube\s+(.+)",
        r"search\s+youtube\s+for\s+(.+)",
        r"play\s+(.+)",
        r"open\s+youtube\s+and\s+search\s+(.+)"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, query_lower)
        if match:
            return match.group(1).strip()
    
    # If no pattern matches, return the whole query
    return query.strip()

@app.post("/youtube-automation")
async def youtube_automation_endpoint(request: QueryRequest):
    """Direct YouTube automation endpoint."""
    if not mcp_session:
        raise HTTPException(status_code=503, detail="MCP session not initialized")
    
    try:
        logging.info(f"🎬 Direct YouTube automation request: {request.query}")
        
        # Use the comprehensive YouTube automation
        success = await mcp_session._comprehensive_youtube_automation(request.query)
        
        if success:
            return QueryResponse(
                response=f"✅ YouTube automation completed successfully! Playing: '{request.query}'",
                success=True
            )
        else:
            return QueryResponse(
                response=f"❌ YouTube automation failed for: '{request.query}'",
                success=False,
                error="YouTube automation failed"
            )
            
    except Exception as e:
        logging.error(f"❌ YouTube automation failed: {e}")
        return QueryResponse(
            response=f"❌ YouTube automation error: {str(e)}",
            success=False,
            error=str(e)
        )

@app.get("/servers")
async def list_servers():
    """List all MCP servers and their status."""
    if not mcp_session:
        raise HTTPException(status_code=503, detail="MCP session not initialized")
    
    try:
        servers_info = []
        for server in mcp_session.servers:
            servers_info.append({
                "name": server.name,
                "initialized": server.session is not None,
                "capabilities": server.capabilities if hasattr(server, 'capabilities') else {}
            })
        
        return {
            "servers": servers_info,
            "count": len(servers_info)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list servers: {str(e)}")

if __name__ == "__main__":
    print("🚀 Starting MCP API Server for Synapse Frontend Integration")
    print("=" * 60)
    print("📡 Server will be available at: http://localhost:8016")
    print("🔧 MCP servers will be initialized on startup")
    print("🌐 Frontend can connect to this server for tools functionality")
    print("🎬 YouTube automation is integrated and ready!")
    print("⚠️  Make sure your .env file has GROQ_API_KEY and GEMINI_API_KEY")
    print("=" * 60)
    
    uvicorn.run(
        "mcp_api_server:app",
        host="0.0.0.0",
        port=8016,
        reload=False,
        log_level="info"
    )

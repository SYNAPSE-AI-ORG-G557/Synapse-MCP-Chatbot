#!/usr/bin/env python
"""
Synapse MCP Bridge Service
FastAPI bridge that routes requests from Synapse-Worker to local MCP Chatbot servers
"""
import asyncio
import json
import logging
import subprocess
import sys
import os
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Synapse MCP Bridge", version="1.0.0")

class AutomationRequest(BaseModel):
    user_request: str
    user_id: str
    conversation_id: Optional[str] = None
    automation_type: Optional[str] = "browser"  # browser, notion, database, windows, airbnb

class MCPBridge:
    def __init__(self):
        self.mcp_api_url = "http://localhost:8016"  # Real MCP API Server
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def start_mcp_api_server(self) -> bool:
        """Start the MCP API server as a subprocess"""
        try:
            # Check if MCP API server is already running
            try:
                response = await self.client.get(f"{self.mcp_api_url}/health")
                if response.status_code == 200:
                    logger.info("MCP API Server is already running")
                    return True
            except:
                pass
            
            # Start the MCP API server
            logger.info("Starting MCP API Server...")
            subprocess.Popen(
                [sys.executable, "mcp_api_server.py"],
                cwd=os.path.dirname(__file__),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for server to start
            for i in range(30):  # Wait up to 30 seconds
                try:
                    response = await self.client.get(f"{self.mcp_api_url}/health")
                    if response.status_code == 200:
                        logger.info("MCP API Server started successfully")
                        return True
                except:
                    await asyncio.sleep(1)
            
            logger.error("Failed to start MCP API Server")
            return False
            
        except Exception as e:
            logger.error(f"Failed to start MCP API server: {e}")
            return False
    
    async def send_request_to_mcp(self, request: str, automation_type: str = "browser") -> Dict[str, Any]:
        """Send a request to the real MCP API server"""
        try:
            # Ensure MCP API server is running
            await self.start_mcp_api_server()
            
            # Route to appropriate MCP server based on automation type
            if automation_type == "browser" or "youtube" in request.lower():
                return await self._handle_browser_request(request)
            elif automation_type == "notion":
                return await self._handle_notion_request(request)
            elif automation_type == "database":
                return await self._handle_database_request(request)
            elif automation_type == "windows":
                return await self._handle_windows_request(request)
            elif automation_type == "airbnb":
                return await self._handle_airbnb_request(request)
            else:
                # Auto-detect based on request content
                return await self._auto_detect_and_handle_request(request)
                
        except Exception as e:
            logger.error(f"Error communicating with MCP API server: {e}")
            return {"status": "error", "message": str(e)}
    
    async def _handle_browser_request(self, request: str) -> Dict[str, Any]:
        """Handle browser automation requests using real MCP server"""
        try:
            # Check if this is a YouTube request
            if any(keyword in request.lower() for keyword in ["youtube", "play", "open youtube", "search youtube"]):
                logger.info(f"YouTube automation request: {request}")
                
                # Use the YouTube automation endpoint
                payload = {
                    "query": request,
                    "user_id": "synapse_user"
                }
                
                response = await self.client.post(
                    f"{self.mcp_api_url}/youtube-automation",
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return {
                        "status": "success",
                        "action": "youtube_automation",
                        "message": result.get("response", "YouTube automation completed"),
                        "browser_type": "real_mcp_browser"
                    }
                else:
                    return {
                        "status": "error",
                        "message": f"YouTube automation failed: {response.text}"
                    }
            
            # Regular browser automation
            payload = {
                "query": request,
                "user_id": "synapse_user"
            }
            
            response = await self.client.post(
                f"{self.mcp_api_url}/query",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "status": "success",
                    "action": "browser_automation",
                    "message": result.get("response", "Browser automation completed"),
                    "browser_type": "real_mcp_browser"
                }
            else:
                return {
                    "status": "error",
                    "message": f"Browser automation failed: {response.text}"
                }
                
        except Exception as e:
            logger.error(f"Error handling browser request: {e}")
            return {"status": "error", "message": str(e)}
    
    def _extract_url(self, request: str) -> Optional[str]:
        """Extract URL from request text"""
        import re
        # Look for URLs in the request
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, request)
        if urls:
            return urls[0]
        
        # Look for common site names
        if "youtube" in request.lower():
            return "https://youtube.com"
        elif "google" in request.lower():
            return "https://google.com"
        elif "gmail" in request.lower():
            return "https://gmail.com"
        elif "github" in request.lower():
            return "https://github.com"
        
        return None
    
    def _extract_selector(self, request: str, action: str) -> Optional[str]:
        """Extract CSS selector or text from request"""
        # Simple extraction - can be enhanced
        if "button" in request.lower():
            return "button"
        elif "link" in request.lower():
            return "a"
        elif "input" in request.lower():
            return "input"
        elif "search" in request.lower():
            return "input[type='search'], input[placeholder*='search']"
        else:
            # Return common selectors
            return "button, a, input"
    
    def _extract_text(self, request: str) -> Optional[str]:
        """Extract text to type from request"""
        # Look for quoted text
        import re
        quoted = re.findall(r'"([^"]*)"', request)
        if quoted:
            return quoted[0]
        
        # Look for text after "type" or "enter"
        if "type" in request.lower():
            parts = request.lower().split("type")
            if len(parts) > 1:
                text = parts[1].strip()
                # Remove common words
                text = text.replace("the text", "").replace("in", "").strip()
                if text:
                    return text
        
        return None
    
    async def _execute_browser_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute browser action using the real browser server"""
        try:
            # This would call the real_browser_server.py MCP server
            # For now, return a mock response
            return {
                "status": "success",
                "action": action,
                "params": params,
                "message": f"Executed {action} with params {params}",
                "browser_type": "real_browser"
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _handle_notion_request(self, request: str) -> Dict[str, Any]:
        """Handle Notion requests using MCP server"""
        try:
            payload = {
                "query": request,
                "user_id": "synapse_user"
            }
            
            response = await self.client.post(
                f"{self.mcp_api_url}/query",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "status": "success",
                    "action": "notion_automation",
                    "message": result.get("response", "Notion automation completed"),
                    "service": "notion_mcp"
                }
            else:
                return {
                    "status": "error",
                    "message": f"Notion automation failed: {response.text}"
                }
                
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _handle_database_request(self, request: str) -> Dict[str, Any]:
        """Handle database requests using MCP server"""
        try:
            payload = {
                "query": request,
                "user_id": "synapse_user"
            }
            
            response = await self.client.post(
                f"{self.mcp_api_url}/query",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "status": "success",
                    "action": "database_automation",
                    "message": result.get("response", "Database automation completed"),
                    "service": "sqlite_mcp"
                }
            else:
                return {
                    "status": "error",
                    "message": f"Database automation failed: {response.text}"
                }
                
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _handle_windows_request(self, request: str) -> Dict[str, Any]:
        """Handle Windows system requests using MCP server"""
        try:
            payload = {
                "query": request,
                "user_id": "synapse_user"
            }
            
            response = await self.client.post(
                f"{self.mcp_api_url}/query",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "status": "success",
                    "action": "windows_automation",
                    "message": result.get("response", "Windows automation completed"),
                    "service": "windows_mcp"
                }
            else:
                return {
                    "status": "error",
                    "message": f"Windows automation failed: {response.text}"
                }
                
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _handle_airbnb_request(self, request: str) -> Dict[str, Any]:
        """Handle Airbnb search requests using MCP server"""
        try:
            payload = {
                "query": request,
                "user_id": "synapse_user"
            }
            
            response = await self.client.post(
                f"{self.mcp_api_url}/query",
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "status": "success",
                    "action": "airbnb_automation",
                    "message": result.get("response", "Airbnb automation completed"),
                    "service": "airbnb_mcp"
                }
            else:
                return {
                    "status": "error",
                    "message": f"Airbnb automation failed: {response.text}"
                }
                
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _auto_detect_and_handle_request(self, request: str) -> Dict[str, Any]:
        """Auto-detect request type and route accordingly"""
        try:
            request_lower = request.lower()
            
            # Detection logic
            if any(word in request_lower for word in ["notion", "page", "workspace"]):
                return await self._handle_notion_request(request)
            elif any(word in request_lower for word in ["database", "table", "sql", "query"]):
                return await self._handle_database_request(request)
            elif any(word in request_lower for word in ["alarm", "schedule", "remind", "time"]):
                return await self._handle_windows_request(request)
            elif any(word in request_lower for word in ["airbnb", "rental", "accommodation", "stay"]):
                return await self._handle_airbnb_request(request)
            else:
                # Default to browser automation
                return await self._handle_browser_request(request)
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _execute_notion_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Notion action"""
        return {
            "status": "success",
            "action": action,
            "params": params,
            "message": f"Notion {action} executed with params {params}",
            "service": "notion"
        }
    
    async def _execute_database_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute database action"""
        return {
            "status": "success",
            "action": action,
            "params": params,
            "message": f"Database {action} executed with params {params}",
            "service": "sqlite"
        }
    
    async def _execute_windows_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Windows system action"""
        return {
            "status": "success",
            "action": action,
            "params": params,
            "message": f"Windows {action} executed with params {params}",
            "service": "windows"
        }
    
    async def _execute_airbnb_action(self, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Airbnb search action"""
        return {
            "status": "success",
            "action": action,
            "params": params,
            "message": f"Airbnb {action} executed with params {params}",
            "service": "airbnb"
        }
    
    def _extract_title(self, request: str) -> str:
        """Extract title from request"""
        import re
        # Look for quoted text or text after "create page"
        quoted = re.findall(r'"([^"]*)"', request)
        if quoted:
            return quoted[0]
        
        if "create page" in request.lower():
            parts = request.lower().split("create page")
            if len(parts) > 1:
                return parts[1].strip()
        
        return "New Page"
    
    def _extract_search_query(self, request: str) -> str:
        """Extract search query from request"""
        import re
        quoted = re.findall(r'"([^"]*)"', request)
        if quoted:
            return quoted[0]
        
        if "search" in request.lower():
            parts = request.lower().split("search")
            if len(parts) > 1:
                return parts[1].strip()
        
        return request
    
    def _extract_comment(self, request: str) -> str:
        """Extract comment from request"""
        import re
        quoted = re.findall(r'"([^"]*)"', request)
        if quoted:
            return quoted[0]
        
        if "comment" in request.lower():
            parts = request.lower().split("comment")
            if len(parts) > 1:
                return parts[1].strip()
        
        return request
    
    def _extract_location(self, request: str) -> str:
        """Extract location from Airbnb request"""
        import re
        # Look for common location patterns
        location_patterns = [
            r'in ([A-Za-z\s,]+)',
            r'at ([A-Za-z\s,]+)',
            r'near ([A-Za-z\s,]+)'
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, request, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return "Unknown location"
    
    def _extract_dates(self, request: str) -> str:
        """Extract dates from Airbnb request"""
        import re
        # Look for date patterns
        date_patterns = [
            r'(\d{1,2}/\d{1,2}/\d{4})',
            r'(\d{4}-\d{2}-\d{2})',
            r'(next week|this week|tomorrow|today)'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, request, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return "No dates specified"

# Initialize bridge
bridge = MCPBridge()

@app.post("/automation/real-browser")
async def real_browser_automation(request: AutomationRequest):
    """Handle all automation requests (browser, notion, database, windows, airbnb)"""
    try:
        logger.info(f"Received automation request: {request.user_request} (type: {request.automation_type})")
        
        # Send request to MCP chatbot with auto-detection
        response = await bridge.send_request_to_mcp(request.user_request, request.automation_type)
        
        return {
            "status": "success",
            "user_id": request.user_id,
            "conversation_id": request.conversation_id,
            "result": response,
            "automation_type": request.automation_type or "auto-detected"
        }
    except Exception as e:
        logger.error(f"Automation request failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/automation/notion")
async def notion_automation(request: AutomationRequest):
    """Handle Notion workspace requests"""
    try:
        logger.info(f"Received Notion request: {request.user_request}")
        
        response = await bridge.send_request_to_mcp(request.user_request, "notion")
        
        return {
            "status": "success",
            "user_id": request.user_id,
            "conversation_id": request.conversation_id,
            "result": response,
            "automation_type": "notion"
        }
    except Exception as e:
        logger.error(f"Notion automation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/automation/database")
async def database_automation(request: AutomationRequest):
    """Handle database requests"""
    try:
        logger.info(f"Received database request: {request.user_request}")
        
        response = await bridge.send_request_to_mcp(request.user_request, "database")
        
        return {
            "status": "success",
            "user_id": request.user_id,
            "conversation_id": request.conversation_id,
            "result": response,
            "automation_type": "database"
        }
    except Exception as e:
        logger.error(f"Database automation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/automation/windows")
async def windows_automation(request: AutomationRequest):
    """Handle Windows system requests"""
    try:
        logger.info(f"Received Windows request: {request.user_request}")
        
        response = await bridge.send_request_to_mcp(request.user_request, "windows")
        
        return {
            "status": "success",
            "user_id": request.user_id,
            "conversation_id": request.conversation_id,
            "result": response,
            "automation_type": "windows"
        }
    except Exception as e:
        logger.error(f"Windows automation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/automation/airbnb")
async def airbnb_automation(request: AutomationRequest):
    """Handle Airbnb search requests"""
    try:
        logger.info(f"Received Airbnb request: {request.user_request}")
        
        response = await bridge.send_request_to_mcp(request.user_request, "airbnb")
        
        return {
            "status": "success",
            "user_id": request.user_id,
            "conversation_id": request.conversation_id,
            "result": response,
            "automation_type": "airbnb"
        }
    except Exception as e:
        logger.error(f"Airbnb automation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "synapse_mcp_bridge",
        "version": "1.0.0"
    }

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Synapse MCP Bridge Service v2.0 - Real MCP Integration",
        "version": "2.0.0",
        "endpoints": {
            "browser_automation": "/automation/real-browser",
            "notion_automation": "/automation/notion", 
            "database_automation": "/automation/database",
            "windows_automation": "/automation/windows",
            "airbnb_automation": "/automation/airbnb",
            "health": "/health"
        },
        "features": {
            "real_browser": "Playwright + Puppeteer via MCP",
            "notion": "Notion workspace management via MCP",
            "database": "SQLite database operations via MCP", 
            "windows": "Windows scheduler and system integration via MCP",
            "airbnb": "Airbnb search and booking via MCP",
            "youtube_automation": "Comprehensive YouTube automation"
        },
        "mcp_server": "http://localhost:8016"
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Synapse MCP Bridge v2.0 on localhost:8015")
    logger.info("This version integrates with the real MCP API Server on port 8016")
    uvicorn.run(app, host="0.0.0.0", port=8015)

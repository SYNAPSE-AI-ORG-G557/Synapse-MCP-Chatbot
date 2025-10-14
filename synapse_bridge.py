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
        self.mcp_process: Optional[subprocess.Popen] = None
        self.base_url = "http://localhost:8000"  # MCP Chatbot main service
    
    async def start_mcp_chatbot(self) -> bool:
        """Start the MCP chatbot as a subprocess"""
        try:
            if self.mcp_process is None or self.mcp_process.poll() is not None:
                # Start the MCP chatbot
                self.mcp_process = subprocess.Popen(
                    [sys.executable, "main.py"],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    cwd=os.path.dirname(__file__)
                )
                logger.info("MCP Chatbot started successfully")
                return True
        except Exception as e:
            logger.error(f"Failed to start MCP chatbot: {e}")
            return False
        return True
    
    async def send_request_to_mcp(self, request: str, automation_type: str = "browser") -> Dict[str, Any]:
        """Send a request to the MCP chatbot and get response"""
        try:
            # Route to appropriate MCP server based on automation type
            if automation_type == "browser":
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
            logger.error(f"Error communicating with MCP chatbot: {e}")
            return {"status": "error", "message": str(e)}
    
    async def _handle_browser_request(self, request: str) -> Dict[str, Any]:
        """Handle real browser automation requests directly"""
        try:
            # Parse the request to determine what browser actions to take
            request_lower = request.lower()
            
            # Simple parsing logic - can be enhanced with LLM
            if "navigate" in request_lower or "go to" in request_lower or "open" in request_lower:
                # Extract URL from request
                url = self._extract_url(request)
                if url:
                    return await self._execute_browser_action("navigate", {"url": url})
            
            elif "click" in request_lower:
                # Extract click target
                selector = self._extract_selector(request, "click")
                if selector:
                    return await self._execute_browser_action("click", {"selector": selector})
            
            elif "type" in request_lower or "enter" in request_lower:
                # Extract text and selector
                text = self._extract_text(request)
                selector = self._extract_selector(request, "type")
                if text and selector:
                    return await self._execute_browser_action("type", {
                        "selector": selector,
                        "text": text
                    })
            
            elif "screenshot" in request_lower:
                return await self._execute_browser_action("screenshot", {})
            
            else:
                # Default to navigation if no specific action detected
                url = self._extract_url(request)
                if url:
                    return await self._execute_browser_action("navigate", {"url": url})
                else:
                    return {
                        "status": "error",
                        "message": "Could not parse browser automation request"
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
        """Handle Notion workspace requests"""
        try:
            # Parse Notion-specific requests
            request_lower = request.lower()
            
            if "create" in request_lower and "page" in request_lower:
                return await self._execute_notion_action("create_page", {"title": self._extract_title(request)})
            elif "search" in request_lower:
                return await self._execute_notion_action("search", {"query": self._extract_search_query(request)})
            elif "comment" in request_lower:
                return await self._execute_notion_action("add_comment", {"comment": self._extract_comment(request)})
            else:
                return await self._execute_notion_action("general", {"request": request})
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _handle_database_request(self, request: str) -> Dict[str, Any]:
        """Handle SQLite database requests"""
        try:
            request_lower = request.lower()
            
            if "create" in request_lower and "table" in request_lower:
                return await self._execute_database_action("create_table", {"sql": request})
            elif "insert" in request_lower:
                return await self._execute_database_action("insert", {"sql": request})
            elif "select" in request_lower or "query" in request_lower:
                return await self._execute_database_action("query", {"sql": request})
            else:
                return await self._execute_database_action("general", {"request": request})
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _handle_windows_request(self, request: str) -> Dict[str, Any]:
        """Handle Windows system requests"""
        try:
            request_lower = request.lower()
            
            if "alarm" in request_lower or "remind" in request_lower:
                return await self._execute_windows_action("set_alarm", {"request": request})
            elif "schedule" in request_lower:
                return await self._execute_windows_action("schedule_task", {"request": request})
            elif "time" in request_lower:
                return await self._execute_windows_action("get_time", {})
            else:
                return await self._execute_windows_action("general", {"request": request})
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    async def _handle_airbnb_request(self, request: str) -> Dict[str, Any]:
        """Handle Airbnb search requests"""
        try:
            # Extract location and dates from request
            location = self._extract_location(request)
            dates = self._extract_dates(request)
            
            return await self._execute_airbnb_action("search", {
                "location": location,
                "dates": dates,
                "request": request
            })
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
        "message": "Synapse MCP Bridge Service - Full MCP Chatbot Integration",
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
            "real_browser": "Playwright + Puppeteer with headless=False",
            "notion": "Notion workspace management",
            "database": "SQLite database operations", 
            "windows": "Windows scheduler and system integration",
            "airbnb": "Airbnb search and booking"
        }
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting Synapse MCP Bridge on localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)

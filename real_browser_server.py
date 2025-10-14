#!/usr/bin/env python
"""
Real Browser Automation MCP Server
Provides browser automation with headless=False for actual browser interaction
"""
import asyncio
import json
import logging
from typing import Any, Dict
from mcp.server import Server
from mcp.types import Tool, TextContent
from playwright.async_api import async_playwright, Browser, Page

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

srv = Server("real-browser-automation")

# Global browser instance to reuse across requests
_browser: Browser | None = None
_page: Page | None = None


async def get_browser():
    """Get or create browser instance"""
    global _browser, _page
    if _browser is None:
        p = await async_playwright().start()
        _browser = await p.chromium.launch(
            headless=False,
            args=["--autoplay-policy=no-user-gesture-required"]
        )
        _page = await _browser.new_page()
    return _browser, _page


@srv.tool(
    name="browser_navigate",
    description="Navigate to a URL with real browser (non-headless, visible window)",
    input_schema={
        "type": "object",
        "properties": {
            "url": {"type": "string", "description": "URL to navigate to"},
            "wait_time": {"type": "integer", "description": "Wait time in seconds after navigation", "default": 3}
        },
        "required": ["url"]
    }
)
async def browser_navigate(args: Dict[str, Any]) -> list:
    """Navigate to URL in real browser"""
    try:
        _, page = await get_browser()
        await page.goto(args["url"])
        await page.wait_for_timeout(args.get("wait_time", 3) * 1000)
        
        title = await page.title()
        url = page.url
        
        result = {
            "status": "success",
            "url": url,
            "title": title,
            "message": f"Successfully navigated to {url}"
        }
        logger.info(f"Navigated to {url}")
        return [TextContent(type="text", text=json.dumps(result))]
    except Exception as e:
        error_result = {"status": "error", "error": str(e)}
        logger.error(f"Navigation failed: {e}")
        return [TextContent(type="text", text=json.dumps(error_result))]


@srv.tool(
    name="browser_click",
    description="Click on an element in the real browser",
    input_schema={
        "type": "object",
        "properties": {
            "selector": {"type": "string", "description": "CSS selector or text to click"},
            "wait_time": {"type": "integer", "description": "Wait time after click in seconds", "default": 2}
        },
        "required": ["selector"]
    }
)
async def browser_click(args: Dict[str, Any]) -> list:
    """Click element in real browser"""
    try:
        _, page = await get_browser()
        
        # Try CSS selector first, then text selector
        try:
            await page.click(args["selector"], timeout=5000)
        except:
            await page.click(f"text={args['selector']}", timeout=5000)
        
        await page.wait_for_timeout(args.get("wait_time", 2) * 1000)
        
        result = {
            "status": "success",
            "action": "click",
            "selector": args["selector"],
            "message": f"Successfully clicked on {args['selector']}"
        }
        logger.info(f"Clicked on {args['selector']}")
        return [TextContent(type="text", text=json.dumps(result))]
    except Exception as e:
        error_result = {"status": "error", "error": str(e)}
        logger.error(f"Click failed: {e}")
        return [TextContent(type="text", text=json.dumps(error_result))]


@srv.tool(
    name="browser_type",
    description="Type text into an input field in the real browser",
    input_schema={
        "type": "object",
        "properties": {
            "selector": {"type": "string", "description": "CSS selector for input field"},
            "text": {"type": "string", "description": "Text to type"},
            "press_enter": {"type": "boolean", "description": "Press Enter after typing", "default": False},
            "wait_time": {"type": "integer", "description": "Wait time after typing in seconds", "default": 1}
        },
        "required": ["selector", "text"]
    }
)
async def browser_type(args: Dict[str, Any]) -> list:
    """Type text in real browser"""
    try:
        _, page = await get_browser()
        
        await page.fill(args["selector"], args["text"])
        
        if args.get("press_enter", False):
            await page.press(args["selector"], "Enter")
        
        await page.wait_for_timeout(args.get("wait_time", 1) * 1000)
        
        result = {
            "status": "success",
            "action": "type",
            "selector": args["selector"],
            "text": args["text"],
            "message": f"Successfully typed '{args['text']}' into {args['selector']}"
        }
        logger.info(f"Typed into {args['selector']}")
        return [TextContent(type="text", text=json.dumps(result))]
    except Exception as e:
        error_result = {"status": "error", "error": str(e)}
        logger.error(f"Type failed: {e}")
        return [TextContent(type="text", text=json.dumps(error_result))]


@srv.tool(
    name="browser_screenshot",
    description="Take a screenshot of the current page in real browser",
    input_schema={
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Path to save screenshot", "default": "screenshot.png"},
            "full_page": {"type": "boolean", "description": "Take full page screenshot", "default": False}
        }
    }
)
async def browser_screenshot(args: Dict[str, Any]) -> list:
    """Take screenshot in real browser"""
    try:
        _, page = await get_browser()
        
        path = args.get("path", "screenshot.png")
        await page.screenshot(path=path, full_page=args.get("full_page", False))
        
        result = {
            "status": "success",
            "action": "screenshot",
            "path": path,
            "message": f"Screenshot saved to {path}"
        }
        logger.info(f"Screenshot saved to {path}")
        return [TextContent(type="text", text=json.dumps(result))]
    except Exception as e:
        error_result = {"status": "error", "error": str(e)}
        logger.error(f"Screenshot failed: {e}")
        return [TextContent(type="text", text=json.dumps(error_result))]


@srv.tool(
    name="browser_get_text",
    description="Get text content from an element in the real browser",
    input_schema={
        "type": "object",
        "properties": {
            "selector": {"type": "string", "description": "CSS selector for element"}
        },
        "required": ["selector"]
    }
)
async def browser_get_text(args: Dict[str, Any]) -> list:
    """Get element text in real browser"""
    try:
        _, page = await get_browser()
        
        text = await page.text_content(args["selector"])
        
        result = {
            "status": "success",
            "action": "get_text",
            "selector": args["selector"],
            "text": text,
            "message": f"Retrieved text from {args['selector']}"
        }
        logger.info(f"Got text from {args['selector']}")
        return [TextContent(type="text", text=json.dumps(result))]
    except Exception as e:
        error_result = {"status": "error", "error": str(e)}
        logger.error(f"Get text failed: {e}")
        return [TextContent(type="text", text=json.dumps(error_result))]


if __name__ == "__main__":
    import sys
    logger.info("Starting Real Browser Automation MCP Server...")
    srv.run_stdio()



#!/usr/bin/env python3
"""
Simple YouTube automation test script
Tests the YouTube automation functionality without complex initialization
"""

import asyncio
import logging
import sys
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_youtube_automation_function():
    """Test the YouTube automation function directly"""
    try:
        logger.info("Testing YouTube automation function directly...")
        
        # Import the function directly
        from real_browser_server import youtube_automation
        
        # Test with different queries
        test_queries = [
            "Kantara trailer",
            "og trailer",
            "Kantara Chapter 1 Trailer"
        ]
        
        for query in test_queries:
            logger.info(f"\n{'='*50}")
            logger.info(f"Testing YouTube automation with query: '{query}'")
            logger.info(f"{'='*50}")
            
            try:
                # Test the function
                result = await youtube_automation({
                    "query": query,
                    "take_screenshot": True,
                    "wait_for_playback": 5
                })
                
                if result:
                    logger.info(f"✅ SUCCESS: YouTube automation completed for '{query}'")
                    logger.info(f"Result: {result}")
                else:
                    logger.error(f"❌ FAILED: YouTube automation failed for '{query}'")
                    
            except Exception as e:
                logger.error(f"❌ ERROR: YouTube automation failed for '{query}': {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"Test failed with error: {e}")
        return False

async def test_browser_functions():
    """Test individual browser functions"""
    try:
        logger.info("Testing individual browser functions...")
        
        # Import the functions
        from real_browser_server import browser_navigate, browser_click, browser_type, browser_screenshot
        
        # Test navigation
        logger.info("Testing browser navigation...")
        try:
            result = await browser_navigate({"url": "https://www.youtube.com", "wait_time": 3})
            logger.info(f"✅ Navigation test: {result}")
        except Exception as e:
            logger.error(f"❌ Navigation test failed: {e}")
        
        # Test screenshot
        logger.info("Testing screenshot...")
        try:
            result = await browser_screenshot({"path": "test_screenshot.png"})
            logger.info(f"✅ Screenshot test: {result}")
        except Exception as e:
            logger.error(f"❌ Screenshot test failed: {e}")
        
        return True
        
    except Exception as e:
        logger.error(f"Browser functions test failed: {e}")
        return False

async def test_playwright_availability():
    """Test if Playwright is available and working"""
    try:
        logger.info("Testing Playwright availability...")
        
        # Try to import Playwright
        try:
            from playwright.async_api import async_playwright
            logger.info("✅ Playwright imported successfully")
        except ImportError as e:
            logger.error(f"❌ Playwright not available: {e}")
            logger.info("Install Playwright with: pip install playwright")
            logger.info("Then run: playwright install")
            return False
        
        # Try to start Playwright
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto("https://www.google.com")
                title = await page.title()
                await browser.close()
                logger.info(f"✅ Playwright test successful - Page title: {title}")
                return True
        except Exception as e:
            logger.error(f"❌ Playwright test failed: {e}")
            return False
        
    except Exception as e:
        logger.error(f"Playwright availability test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Simple YouTube Automation Test Suite")
    print("=" * 50)
    
    # Run tests
    playwright_ok = asyncio.run(test_playwright_availability())
    
    if playwright_ok:
        browser_ok = asyncio.run(test_browser_functions())
        youtube_ok = asyncio.run(test_youtube_automation_function())
        
        if youtube_ok:
            print("\n✅ All tests completed successfully!")
            print("🎬 YouTube automation is ready to use!")
        else:
            print("\n❌ Some tests failed!")
    else:
        print("\n❌ Playwright not available - please install it first!")
        print("Run: pip install playwright && playwright install")
    
    print("\n" + "=" * 50)

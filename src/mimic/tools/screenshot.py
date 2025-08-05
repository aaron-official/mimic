"""Screenshot Capture Tool

Captures screenshots of running web applications for visual verification.
"""

import os
from datetime import datetime
from typing import Optional

from langchain_core.tools import tool


@tool
def capture_screenshot(
    url: str,
    output_path: Optional[str] = None,
    description: str = "screenshot"
) -> str:
    """Captures a screenshot of a running web application for visual verification.
    
    Args:
        url: The URL to capture (e.g., "http://localhost:3000", "http://localhost:5173")
        output_path: Optional path to save the screenshot. If not provided,
                    saves to /workspace/screenshots/ with timestamp
        description: Brief description for the filename (e.g., "homepage_desktop",
                    "mobile_nav", "after_header_fix")
    
    Returns:
        Path to the saved screenshot or error message
        
    Note:
        This requires playwright to be installed. Run:
        pip install playwright && playwright install chromium
    """
    try:
        # Create screenshots directory if needed
        screenshot_dir = "/workspace/screenshots"
        os.makedirs(screenshot_dir, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_description = description.replace(" ", "_").lower()
        
        if output_path:
            final_path = output_path
        else:
            final_path = f"{screenshot_dir}/{timestamp}_{safe_description}.png"
        
        # Attempt to use playwright for screenshot
        try:
            from playwright.sync_api import sync_playwright
            
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url, wait_until="networkidle", timeout=30000)
                page.screenshot(path=final_path, full_page=True)
                browser.close()
            
            return f"📸 Screenshot saved to: {final_path}"
            
        except ImportError:
            return (
                "❌ Playwright not installed. Install with:\n"
                "pip install playwright && playwright install chromium\n\n"
                f"Would have saved to: {final_path}"
            )
        
    except Exception as e:
        return f"❌ Screenshot failed: {str(e)}"


@tool
def capture_screenshot_at_breakpoints(url: str, component_name: str = "page") -> str:
    """Captures screenshots at multiple responsive breakpoints.
    
    Args:
        url: The URL to capture
        component_name: Name of the component/page being tested
    
    Returns:
        Summary of all captured screenshots
    """
    breakpoints = [
        ("mobile", 375, 667),
        ("tablet", 768, 1024),
        ("desktop", 1280, 720),
        ("wide", 1440, 900),
    ]
    
    results = []
    
    try:
        from playwright.sync_api import sync_playwright
        
        screenshot_dir = "/workspace/screenshots"
        os.makedirs(screenshot_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            
            for name, width, height in breakpoints:
                page = browser.new_page(viewport={"width": width, "height": height})
                page.goto(url, wait_until="networkidle", timeout=30000)
                
                path = f"{screenshot_dir}/{timestamp}_{component_name}_{name}_{width}px.png"
                page.screenshot(path=path, full_page=True)
                results.append(f"📸 {name} ({width}px): {path}")
                page.close()
            
            browser.close()
        
        return "\n".join(results)
        
    except ImportError:
        return "❌ Playwright not installed. Run: pip install playwright && playwright install chromium"
    except Exception as e:
        return f"❌ Screenshot capture failed: {str(e)}"

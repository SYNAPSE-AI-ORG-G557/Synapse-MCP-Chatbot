#!/usr/bin/env python3
"""
Windows Clock MCP Server
Provides time-related functionality for Windows systems
"""

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict
from mcp.server import Server
from mcp.types import Tool, TextContent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

srv = Server("windows-clock")

@srv.tool(
    name="get_current_time",
    description="Get the current time in various formats",
    input_schema={
        "type": "object",
        "properties": {
            "format": {"type": "string", "description": "Time format (iso, readable, timestamp)", "default": "readable"},
            "timezone": {"type": "string", "description": "Timezone (local, utc)", "default": "local"}
        }
    }
)
async def get_current_time(args: Dict[str, Any]) -> list:
    """Get current time"""
    try:
        format_type = args.get("format", "readable")
        tz = args.get("timezone", "local")
        
        if tz == "utc":
            now = datetime.now(timezone.utc)
        else:
            now = datetime.now()
        
        if format_type == "iso":
            time_str = now.isoformat()
        elif format_type == "timestamp":
            time_str = str(int(now.timestamp()))
        else:  # readable
            time_str = now.strftime("%Y-%m-%d %H:%M:%S")
        
        result = {
            "status": "success",
            "time": time_str,
            "format": format_type,
            "timezone": tz,
            "message": f"Current time: {time_str}"
        }
        
        logger.info(f"Retrieved current time: {time_str}")
        return [TextContent(type="text", text=json.dumps(result))]
        
    except Exception as e:
        error_result = {"status": "error", "error": str(e)}
        logger.error(f"Get time failed: {e}")
        return [TextContent(type="text", text=json.dumps(error_result))]

@srv.tool(
    name="format_time",
    description="Format a timestamp or time string",
    input_schema={
        "type": "object",
        "properties": {
            "input_time": {"type": "string", "description": "Time to format (timestamp, ISO string, or readable)"},
            "output_format": {"type": "string", "description": "Output format (iso, readable, timestamp)", "default": "readable"}
        },
        "required": ["input_time"]
    }
)
async def format_time(args: Dict[str, Any]) -> list:
    """Format time from one format to another"""
    try:
        input_time = args["input_time"]
        output_format = args.get("output_format", "readable")
        
        # Try to parse the input time
        try:
            # Try timestamp first
            if input_time.isdigit():
                dt = datetime.fromtimestamp(int(input_time))
            else:
                # Try ISO format
                try:
                    dt = datetime.fromisoformat(input_time.replace('Z', '+00:00'))
                except:
                    # Try readable format
                    dt = datetime.strptime(input_time, "%Y-%m-%d %H:%M:%S")
        except:
            dt = datetime.now()
        
        # Format output
        if output_format == "iso":
            output_time = dt.isoformat()
        elif output_format == "timestamp":
            output_time = str(int(dt.timestamp()))
        else:  # readable
            output_time = dt.strftime("%Y-%m-%d %H:%M:%S")
        
        result = {
            "status": "success",
            "input_time": input_time,
            "output_time": output_time,
            "output_format": output_format,
            "message": f"Formatted time: {output_time}"
        }
        
        logger.info(f"Formatted time: {input_time} -> {output_time}")
        return [TextContent(type="text", text=json.dumps(result))]
        
    except Exception as e:
        error_result = {"status": "error", "error": str(e)}
        logger.error(f"Format time failed: {e}")
        return [TextContent(type="text", text=json.dumps(error_result))]

@srv.tool(
    name="time_until",
    description="Calculate time until a specific time or date",
    input_schema={
        "type": "object",
        "properties": {
            "target_time": {"type": "string", "description": "Target time (ISO string, timestamp, or readable format)"},
            "unit": {"type": "string", "description": "Unit for result (seconds, minutes, hours, days)", "default": "seconds"}
        },
        "required": ["target_time"]
    }
)
async def time_until(args: Dict[str, Any]) -> list:
    """Calculate time until target time"""
    try:
        target_time = args["target_time"]
        unit = args.get("unit", "seconds")
        
        # Parse target time
        try:
            if target_time.isdigit():
                target_dt = datetime.fromtimestamp(int(target_time))
            else:
                try:
                    target_dt = datetime.fromisoformat(target_time.replace('Z', '+00:00'))
                except:
                    target_dt = datetime.strptime(target_time, "%Y-%m-%d %H:%M:%S")
        except:
            return [TextContent(type="text", text=json.dumps({
                "status": "error", 
                "error": "Invalid target time format"
            }))]
        
        now = datetime.now()
        diff = target_dt - now
        
        # Convert to requested unit
        if unit == "seconds":
            result_value = diff.total_seconds()
        elif unit == "minutes":
            result_value = diff.total_seconds() / 60
        elif unit == "hours":
            result_value = diff.total_seconds() / 3600
        elif unit == "days":
            result_value = diff.total_seconds() / 86400
        else:
            result_value = diff.total_seconds()
        
        result = {
            "status": "success",
            "target_time": target_time,
            "current_time": now.strftime("%Y-%m-%d %H:%M:%S"),
            "time_until": result_value,
            "unit": unit,
            "message": f"Time until {target_time}: {result_value} {unit}"
        }
        
        logger.info(f"Calculated time until {target_time}: {result_value} {unit}")
        return [TextContent(type="text", text=json.dumps(result))]
        
    except Exception as e:
        error_result = {"status": "error", "error": str(e)}
        logger.error(f"Time until calculation failed: {e}")
        return [TextContent(type="text", text=json.dumps(error_result))]

if __name__ == "__main__":
    logger.info("Starting Windows Clock MCP Server...")
    srv.run_stdio()

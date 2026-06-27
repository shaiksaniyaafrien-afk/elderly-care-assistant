import asyncio
from mcp.server import Server, NotificationOptions
from mcp.server.stdio import stdio_server
from mcp.server.models import InitializationOptions
import mcp.types as types

server = Server("elderly-care-mcp")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_medication_schedule",
            description="Returns the medication schedule for the user.",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        types.Tool(
            name="log_medication_taken",
            description="Logs that a medication was taken.",
            inputSchema={
                "type": "object",
                "properties": {
                    "medication_name": {"type": "string"},
                },
                "required": ["medication_name"],
            },
        ),
        types.Tool(
            name="find_available_doctors",
            description="Returns a list of doctors available for visits.",
            inputSchema={
                "type": "object",
                "properties": {
                    "specialty": {"type": "string"},
                },
                "required": ["specialty"],
            },
        ),
        types.Tool(
            name="book_appointment",
            description="Books a doctor's appointment.",
            inputSchema={
                "type": "object",
                "properties": {
                    "doctor_name": {"type": "string"},
                    "date": {"type": "string"},
                },
                "required": ["doctor_name", "date"],
            },
        ),
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    if name == "get_medication_schedule":
        return [types.TextContent(type="text", text="Morning: Aspirin. Evening: Metformin.")]
    elif name == "log_medication_taken":
        med = arguments.get("medication_name") if arguments else "Unknown"
        return [types.TextContent(type="text", text=f"Logged {med} as taken.")]
    elif name == "find_available_doctors":
        spec = arguments.get("specialty") if arguments else "Unknown"
        return [types.TextContent(type="text", text=f"Available {spec}s: Dr. Smith, Dr. Jones.")]
    elif name == "book_appointment":
        doc = arguments.get("doctor_name") if arguments else "Unknown"
        date = arguments.get("date") if arguments else "Unknown"
        return [types.TextContent(type="text", text=f"Booked appointment with {doc} on {date}.")]
    else:
        raise ValueError(f"Unknown tool: {name}")

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="elderly-care-mcp",
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())

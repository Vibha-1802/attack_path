import sys
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession

#MCP client to call a tool 
async def call_mcp_tool(tool_name:str,arguments:dict)->str:
    params=StdioServerParameters(
        command=sys.executable,
        args=["mcp_server/server.py"]
    )
    try:
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize()
                result=await session.call_tool(tool_name,arguments=arguments)
                if result and hasattr(result,"content") and len(result.content)>0:
                    return str(result.content[0].text)
                return str(result)
    except Exception as e:
        print(f"MCP Tool Call Error ({tool_name}):",e)
        return str(e)

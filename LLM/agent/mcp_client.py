import sys
import asyncio
from contextlib import AsyncExitStack
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession

_mcp_stack=None
_mcp_session=None
_mcp_lock=asyncio.Lock()

async def get_mcp_session():
    global _mcp_stack,_mcp_session
    if _mcp_session is not None:
        return _mcp_session
        
    async with _mcp_lock:
        if _mcp_session is not None:
            return _mcp_session
            
        _mcp_stack=AsyncExitStack()
        params=StdioServerParameters(
            command=sys.executable,
            args=["mcp_server/server.py"]
        )
        try:
            read,write=await _mcp_stack.enter_async_context(stdio_client(params))
            session=await _mcp_stack.enter_async_context(ClientSession(read,write))
            await session.initialize()
            _mcp_session=session
            return _mcp_session
        except Exception as e:
            await _mcp_stack.aclose()
            raise e

#MCP client to call tool 
async def call_mcp_tool(tool_name:str,arguments:dict)->str:
    try:
        session=await get_mcp_session()
        result=await session.call_tool(tool_name,arguments=arguments)
        if result and hasattr(result,"content") and len(result.content)>0:
            return str(result.content[0].text)
        return str(result)
    except Exception as e:
        print(f"MCP Tool Call Error ({tool_name}):",e)
        return str(e)

async def close_mcp_session():
    global _mcp_stack,_mcp_session
    if _mcp_stack is not None:
        await _mcp_stack.aclose()
        _mcp_stack=None
        _mcp_session=None

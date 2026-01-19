from aiohttp import web
from config import POWERED_BY


routes = web.RouteTableDef()


@routes.get("/", allow_head=True)
async def root_route_handler(request):
    return web.json_response(
        {
            "status": "running",
            "message": f"Bot is running! {POWERED_BY}"
        }
    )


from plugins.web_server import web_server

__all__ = ["web_server", "routes"]

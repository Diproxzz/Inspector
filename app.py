import asyncio
import os
import time
import uvicorn

try:
    import spaces
    import gradio as gr
except Exception as e:
    spaces = None
    gr = None
    print(f"Optional spaces/gradio import skipped: {e}")

from fastapi.responses import FileResponse
from backend.database import init_db
from backend.main import app as backend_app

if spaces is not None and gr is not None:
    @spaces.GPU
    def _zerogpu_noop():
        return None

    with gr.Blocks() as _hf_demo:
        _btn = gr.Button("Inspector")
        _btn.click(_zerogpu_noop)

    asyncio.run(init_db())

    # Disable Gradio's Node SSR proxy so FastAPI serves "/" and "/api/*" directly
    _hf_demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        ssr_mode=False,
        prevent_thread_lock=True,
    )

    frontend_index = os.path.join(os.path.dirname(__file__), "frontend", "index.html")

    async def _serve_index():
        return FileResponse(frontend_index)

    api_routes = [r for r in backend_app.routes if getattr(r, "path", "").startswith("/api")]
    for r in reversed(api_routes):
        _hf_demo.app.router.routes.insert(0, r)

    _hf_demo.app.add_api_route("/", _serve_index, methods=["GET"], include_in_schema=False)
    _hf_demo.app.router.routes.insert(0, _hf_demo.app.router.routes.pop())

    while True:
        time.sleep(3600)

elif __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(backend_app, host="0.0.0.0", port=port)

import os
import uvicorn

try:
    import spaces
    import gradio as gr
except Exception as e:
    spaces = None
    gr = None
    print(f"Optional spaces/gradio import skipped: {e}")

from backend.main import app

if spaces is not None:
    @spaces.GPU
    def _zerogpu_noop():
        return "ok"

    if gr is not None:
        with gr.Blocks() as _hf_demo:
            _btn = gr.Button("Run")
            _btn.click(_zerogpu_noop)
        app = gr.mount_gradio_app(app, _hf_demo, path="/hf-gradio")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    uvicorn.run(app, host="0.0.0.0", port=port)

import os
import subprocess
from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse

app = FastAPI()

_streamlit_proc = None

def _start_streamlit():
    global _streamlit_proc
    if _streamlit_proc is None:
        port = os.getenv("PORT", "8080")
        cmd = [
            "streamlit",
            "run",
            "app.py",
            f"--server.port={port}",
            "--server.headless=true",
            "--browser.serverAddress=0.0.0.0"
        ]
        _streamlit_proc = subprocess.Popen(
            cmd,
            cwd=os.getenv("PWD", "."),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

@app.get("/{full_path:path}", response_class=HTMLResponse)
async def proxy(full_path: str):
    _start_streamlit()
    return Response(status_code=302, headers={"Location": "/"})

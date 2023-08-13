import os,re,socket,sqlite3
from pathlib import Path
from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI,HTTPException,Header
from fastapi.responses import FileResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from simulation import Config
from registry import Registry, Conflict
from fastapi.exceptions import RequestValidationError

ROOT=Path(__file__).resolve().parent

@asynccontextmanager
async def lifespan(app):
    tag=os.getenv("RUNWAY_PROBE","")
    if tag and not re.fullmatch("[a-f0-9]{32}",tag):
        raise RuntimeError("Invalid probe ID")
    app.state.registry=Registry(ROOT/".runtime"/(tag+"runs.sqlite"))
    yield

app=FastAPI(lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=["127.0.0.1","localhost","testserver"])
app.mount("/static",StaticFiles(directory=ROOT/"static"))
app.mount("/vendor",StaticFiles(directory=ROOT/".runtime/vendor"))

@app.middleware("http")
async def local_only(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
        "connect-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'self'"
    )
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    # Validation details may contain names or other submitted values.
    return JSONResponse(status_code=422, content={"detail":"Check the scenario ID and input ranges."})


@app.exception_handler(sqlite3.DatabaseError)
async def storage(request,exc):
    return JSONResponse(status_code=503,content={"detail":"Storage unavailable. Check lock and registry integrity."})

@app.get("/")
def home():
    return FileResponse(ROOT/"static/index.html")

@app.get("/runs")
def recent():
    return app.state.registry.recent()

@app.get("/runs/{key}")
def fetch(key:str):
    if not re.fullmatch(r"[0-9a-f]{32}", key):
        raise HTTPException(404)
    row=app.state.registry.get(key)
    if not row:
        raise HTTPException(404)
    return row

@app.post("/runs")
def run(config:Config,x_lab:str=Header("")):
    if x_lab!="local":
        raise HTTPException(403)
    try:
        return app.state.registry.run(config)
    except Conflict:
        raise HTTPException(409,"Conflicting request ID")

if __name__=="__main__":
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        print(f"Runway http://127.0.0.1:{sock.getsockname()[1]}",flush=True)
        service = uvicorn.Server(uvicorn.Config(app,access_log=False))
        marker = os.environ.get("RUNWAY_PROBE","")
        if re.fullmatch("[a-f0-9]{32}",marker):
            import threading,time
            def watch():
                path=ROOT/".runtime"/(marker+("1" if os.getenv("RUNWAY_STOP")=="1" else "0"))
                for _ in range(900):
                    if path.exists():
                        break
                    time.sleep(.1)
                service.should_exit=True
            threading.Thread(target=watch,daemon=True).start()
        service.run(sockets=[sock])

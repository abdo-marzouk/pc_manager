from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

from app.db import engine_close, init_db

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_PATH = BASE_DIR / "templates"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield
    engine_close()

app = FastAPI()
templates = Jinja2Templates(directory=str(TEMPLATES_PATH))


@app.get("/")
def read_root(request_obj: Request):
    template_response = templates.TemplateResponse(
        request=request_obj,
        name="index.html",
        context={"title": "PC Manager", "message": "henlo my fren"}
    )
    return template_response


@app.get("/health")
def read_health():
    return {"status": "ok"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}

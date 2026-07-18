from fastapi import FastAPI
from fastapi.templating import Jinja2Templates

from routes.analysis import router as analysis_router
from routes.mapping_resolution import router as mapping_resolution_router
from routes.pages import router as pages_router
from routes.upload import router as upload_router

app = FastAPI()
templates = Jinja2Templates(directory="templates")

app.include_router(upload_router)
app.include_router(analysis_router)
app.include_router(mapping_resolution_router)
app.include_router(pages_router)


@app.on_event("startup")
def on_startup():
    try:
        from database import create_db_and_tables

        create_db_and_tables()
    except RuntimeError as exc:
        print(f"Database initialization skipped: {exc}")

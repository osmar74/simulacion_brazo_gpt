from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.controllers.page_controller import router as page_router
from app.controllers.simulation_controller import router as simulation_router

app = FastAPI(
    title="Simulación de Brazo Robótico",
    description="Proyecto full stack con FastAPI, MVC y canvas.",
    version="1.0.0"
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(page_router)
app.include_router(simulation_router)
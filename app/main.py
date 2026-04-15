from fastapi import FastAPI

app = FastAPI(
    title="Simulación de Brazo Robótico",
    description="Base inicial del proyecto full stack con FastAPI.",
    version="1.0.0"
)


@app.get("/")
def read_root() -> dict:
    return {
        "message": "Proyecto base de simulación de brazo robótico funcionando correctamente."
    }


@app.get("/health")
def health_check() -> dict:
    return {
        "status": "ok"
    }
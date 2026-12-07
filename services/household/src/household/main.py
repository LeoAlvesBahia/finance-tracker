from fastapi import FastAPI

app = FastAPI(title="household")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}

from fastapi import FastAPI

app = FastAPI(title="identity")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}

from typing import Annotated

from fastapi import Depends, FastAPI

from ledger.auth import CurrentUser, get_current_user

app = FastAPI(title="ledger")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/me")
async def me(user: Annotated[CurrentUser, Depends(get_current_user)]) -> dict[str, str]:
    return {"user_id": user.id}

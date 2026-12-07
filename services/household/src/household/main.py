from typing import Annotated

from fastapi import Depends, FastAPI

from household.auth import CurrentUser, get_current_user

app = FastAPI(title="household")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/me")
async def me(user: Annotated[CurrentUser, Depends(get_current_user)]) -> dict[str, str]:
    return {"user_id": user.id}

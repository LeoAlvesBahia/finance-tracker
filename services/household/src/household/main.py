from typing import Annotated

from fastapi import Depends, FastAPI

from household.auth import get_current_user_id
from household.config import get_settings

app = FastAPI(
    title="household",
    # /docs signs in on the provider's page with the authorization code flow
    # and PKCE. The app client is public, so there's no client secret.
    swagger_ui_init_oauth={
        "clientId": get_settings().auth_client_id,
        "usePkceWithAuthorizationCodeGrant": True,
    },
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/me")
async def me(user_id: Annotated[str, Depends(get_current_user_id)]) -> dict[str, str]:
    return {"user_id": user_id}

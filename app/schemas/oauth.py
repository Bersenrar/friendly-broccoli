from datetime import datetime

from pydantic import BaseModel


class OAuthToken(BaseModel):
    access_token: str
    refresh_token: str | None = None
    expires_at: datetime
    scopes: str | None = None


class OAuthCallbackResult(BaseModel):
    provider: str
    connected: bool
    expires_at: datetime

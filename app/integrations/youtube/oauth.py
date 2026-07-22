from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx

from app.core.config import get_settings
from app.schemas.oauth import OAuthToken


class GoogleOAuthService:
    authorize_url = "https://accounts.google.com/o/oauth2/v2/auth"
    token_url = "https://oauth2.googleapis.com/token"

    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        self.settings = get_settings()
        self.http = http_client or httpx.AsyncClient(timeout=15)

    def get_authorization_url(self, state: str) -> str:
        if self.settings.oauth_mock_mode:
            return f"{self.settings.base_url}/oauth/youtube/mock-authorize?state={state}"

        params = {
            "client_id": self.settings.google_client_id,
            "redirect_uri": self.settings.google_redirect_uri,
            "response_type": "code",
            "scope": "https://www.googleapis.com/auth/youtube.readonly",
            "access_type": "offline",
            "include_granted_scopes": "true",
            "prompt": "consent",
            "state": state,
        }
        return f"{self.authorize_url}?{urlencode(params)}"

    async def exchange_code(self, code: str) -> OAuthToken:
        if self.settings.oauth_mock_mode:
            return OAuthToken(
                access_token=f"mock_access_{code}",
                refresh_token=f"mock_refresh_{code}",
                expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
                scopes="youtube.readonly",
            )

        response = await self.http.post(
            self.token_url,
            data={
                "client_id": self.settings.google_client_id,
                "client_secret": self.settings.google_client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": self.settings.google_redirect_uri,
            },
        )
        response.raise_for_status()
        data = response.json()
        return OAuthToken(
            access_token=data["access_token"],
            refresh_token=data.get("refresh_token"),
            expires_at=datetime.now(timezone.utc) + timedelta(seconds=int(data["expires_in"])),
            scopes=data.get("scope"),
        )

    async def refresh_access_token(self, refresh_token: str) -> OAuthToken:
        if self.settings.oauth_mock_mode:
            return OAuthToken(
                access_token="mock_refreshed_access_token",
                refresh_token=refresh_token,
                expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
                scopes="youtube.readonly",
            )

        response = await self.http.post(
            self.token_url,
            data={
                "client_id": self.settings.google_client_id,
                "client_secret": self.settings.google_client_secret,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token",
            },
        )
        response.raise_for_status()
        data = response.json()
        return OAuthToken(
            access_token=data["access_token"],
            refresh_token=refresh_token,
            expires_at=datetime.now(timezone.utc) + timedelta(seconds=int(data["expires_in"])),
            scopes=data.get("scope"),
        )

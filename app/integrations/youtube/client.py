from datetime import datetime, timezone

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import TokenCipher
from app.integrations.youtube.oauth import GoogleOAuthService
from app.models.oauth_account import OAuthAccount
from app.schemas.youtube import ChannelStats


class YouTubeClient:
    api_url = "https://www.googleapis.com/youtube/v3/channels"

    def __init__(
        self,
        session: AsyncSession,
        oauth: GoogleOAuthService | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.session = session
        self.oauth = oauth or GoogleOAuthService()
        self.http = http_client or httpx.AsyncClient(timeout=15)
        self.cipher = TokenCipher()
        self.settings = get_settings()

    async def _get_valid_token(self, account: OAuthAccount) -> str:
        now = datetime.now(timezone.utc)
        expires_at = account.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        access_token = self.cipher.decrypt(account.access_token)
        if expires_at > now:
            return access_token or ""

        refresh_token = self.cipher.decrypt(account.refresh_token)
        if not refresh_token:
            raise RuntimeError("OAuth access token expired and no refresh token is available")

        new_tokens = await self.oauth.refresh_access_token(refresh_token)
        account.access_token = self.cipher.encrypt(new_tokens.access_token) or ""
        account.refresh_token = self.cipher.encrypt(new_tokens.refresh_token or refresh_token)
        account.expires_at = new_tokens.expires_at
        account.scopes = new_tokens.scopes or account.scopes
        await self.session.commit()
        return new_tokens.access_token

    async def get_channel(self, account: OAuthAccount) -> ChannelStats:
        token = await self._get_valid_token(account)

        if self.settings.oauth_mock_mode:
            return ChannelStats(
                channel_id="UC_DEMO_CHANNEL",
                title="Demo Creator Channel",
                subscriber_count=12_540,
                view_count=1_845_230,
                video_count=186,
            )

        response = await self.http.get(
            self.api_url,
            params={"part": "snippet,statistics", "mine": "true"},
            headers={"Authorization": f"Bearer {token}"},
        )
        response.raise_for_status()
        items = response.json().get("items", [])
        if not items:
            raise RuntimeError("No YouTube channel found for the connected account")

        item = items[0]
        stats = item["statistics"]
        return ChannelStats(
            channel_id=item["id"],
            title=item["snippet"]["title"],
            subscriber_count=int(stats.get("subscriberCount", 0)),
            view_count=int(stats.get("viewCount", 0)),
            video_count=int(stats.get("videoCount", 0)),
        )

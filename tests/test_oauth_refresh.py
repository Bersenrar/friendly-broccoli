from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.base import Base
from app.integrations.youtube.client import YouTubeClient
from app.models.oauth_account import OAuthAccount
from app.models.user import User
from app.schemas.oauth import OAuthToken


class FakeOAuthService:
    async def refresh_access_token(self, refresh_token: str) -> OAuthToken:
        assert refresh_token == "refresh-1"
        return OAuthToken(
            access_token="new-access-token",
            refresh_token=refresh_token,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            scopes="youtube.readonly",
        )


@pytest.mark.asyncio
async def test_expired_access_token_is_refreshed() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    Session = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with Session() as session:
        user = User(email="test@example.com")
        session.add(user)
        await session.flush()
        account = OAuthAccount(
            user_id=user.id,
            provider="google",
            access_token="expired",
            refresh_token="refresh-1",
            expires_at=datetime.now(timezone.utc) - timedelta(minutes=1),
        )
        session.add(account)
        await session.commit()

        client = YouTubeClient(session=session, oauth=FakeOAuthService())
        token = await client._get_valid_token(account)

        assert token == "new-access-token"
        assert account.access_token == "new-access-token"
        assert account.expires_at > datetime.now(timezone.utc)

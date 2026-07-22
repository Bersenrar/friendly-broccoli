from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.db.base import Base
from app.models.channel_snapshot import ChannelSnapshot
from app.models.oauth_account import OAuthAccount
from app.models.user import User
from app.services.sync import YouTubeSyncService


@pytest.mark.asyncio
async def test_mock_sync_persists_snapshot() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    Session = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with Session() as session:
        user = User(email="sync@example.com")
        session.add(user)
        await session.flush()
        account = OAuthAccount(
            user_id=user.id,
            provider="google",
            access_token="valid",
            refresh_token="refresh",
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        )
        session.add(account)
        await session.commit()
        await session.refresh(account)

        snapshot = await YouTubeSyncService(session).sync_account(account)
        stored = await session.scalar(select(ChannelSnapshot).where(ChannelSnapshot.id == snapshot.id))

        assert stored is not None
        assert stored.subscriber_count == 12540
        assert stored.view_count == 1845230

from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.youtube.client import YouTubeClient
from app.models.channel_snapshot import ChannelSnapshot
from app.models.oauth_account import OAuthAccount


class YouTubeSyncService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.client = YouTubeClient(session)

    async def sync_account(self, account: OAuthAccount) -> ChannelSnapshot:
        channel = await self.client.get_channel(account)
        snapshot = ChannelSnapshot(
            oauth_account_id=account.id,
            subscriber_count=channel.subscriber_count,
            view_count=channel.view_count,
            video_count=channel.video_count,
        )
        self.session.add(snapshot)
        await self.session.commit()
        await self.session.refresh(snapshot)
        return snapshot

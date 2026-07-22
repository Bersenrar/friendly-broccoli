from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_google_account
from app.db.session import get_session
from app.integrations.youtube.client import YouTubeClient
from app.models.oauth_account import OAuthAccount
from app.schemas.youtube import ChannelStats, SnapshotOut
from app.services.sync import YouTubeSyncService

router = APIRouter(prefix="/youtube", tags=["youtube"])


@router.get("/channel", response_model=ChannelStats)
async def get_channel(
    account: OAuthAccount = Depends(get_google_account),
    session: AsyncSession = Depends(get_session),
) -> ChannelStats:
    return await YouTubeClient(session).get_channel(account)


@router.post("/sync", response_model=SnapshotOut)
async def sync_channel(
    account: OAuthAccount = Depends(get_google_account),
    session: AsyncSession = Depends(get_session),
) -> SnapshotOut:
    return await YouTubeSyncService(session).sync_account(account)

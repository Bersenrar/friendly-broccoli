from datetime import datetime

from pydantic import BaseModel


class ChannelStats(BaseModel):
    channel_id: str
    title: str
    subscriber_count: int
    view_count: int
    video_count: int


class SnapshotOut(BaseModel):
    id: int
    subscriber_count: int
    view_count: int
    video_count: int
    collected_at: datetime

    model_config = {"from_attributes": True}

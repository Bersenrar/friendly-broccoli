from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.models.oauth_account import OAuthAccount
from app.models.user import User


async def get_demo_user(session: AsyncSession = Depends(get_session)) -> User:
    user = await session.scalar(select(User).where(User.email == "demo@example.com"))
    if user is None:
        user = User(email="demo@example.com")
        session.add(user)
        await session.commit()
        await session.refresh(user)
    return user


async def get_google_account(
    user: User = Depends(get_demo_user),
    session: AsyncSession = Depends(get_session),
) -> OAuthAccount:
    account = await session.scalar(
        select(OAuthAccount).where(
            OAuthAccount.user_id == user.id,
            OAuthAccount.provider == "google",
        )
    )
    if account is None:
        raise HTTPException(status_code=404, detail="YouTube account is not connected")
    return account

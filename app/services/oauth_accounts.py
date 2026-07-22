from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import TokenCipher
from app.models.oauth_account import OAuthAccount
from app.schemas.oauth import OAuthToken


class OAuthAccountService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.cipher = TokenCipher()

    async def upsert_google_account(self, user_id: int, token: OAuthToken) -> OAuthAccount:
        account = await self.session.scalar(
            select(OAuthAccount).where(
                OAuthAccount.user_id == user_id,
                OAuthAccount.provider == "google",
            )
        )

        if account is None:
            account = OAuthAccount(
                user_id=user_id,
                provider="google",
                access_token="",
                expires_at=token.expires_at,
            )
            self.session.add(account)

        account.access_token = self.cipher.encrypt(token.access_token) or ""
        if token.refresh_token:
            account.refresh_token = self.cipher.encrypt(token.refresh_token)
        account.expires_at = token.expires_at
        account.scopes = token.scopes

        await self.session.commit()
        await self.session.refresh(account)
        return account

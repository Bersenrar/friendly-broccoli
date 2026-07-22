import secrets
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_demo_user
from app.core.config import get_settings
from app.db.session import get_session
from app.integrations.youtube.oauth import GoogleOAuthService
from app.models.user import User
from app.schemas.oauth import OAuthCallbackResult
from app.services.oauth_accounts import OAuthAccountService

router = APIRouter(prefix="/oauth/youtube", tags=["oauth"])
settings = get_settings()


@router.get("/connect")
async def connect_youtube(user: User = Depends(get_demo_user)) -> RedirectResponse:
    state = f"{user.id}:{secrets.token_urlsafe(16)}"
    url = GoogleOAuthService().get_authorization_url(state)
    return RedirectResponse(url)


@router.get("/mock-authorize")
async def mock_authorize(state: str = Query(...)) -> RedirectResponse:
    if not settings.oauth_mock_mode:
        raise HTTPException(status_code=404, detail="Mock OAuth is disabled")
    params = urlencode({"code": "demo-code", "state": state})
    return RedirectResponse(f"{settings.google_redirect_uri}?{params}")


@router.get("/callback", response_model=OAuthCallbackResult)
async def youtube_callback(
    code: str,
    state: str,
    user: User = Depends(get_demo_user),
    session: AsyncSession = Depends(get_session),
) -> OAuthCallbackResult:
    try:
        state_user_id = int(state.split(":", 1)[0])
    except (ValueError, IndexError) as exc:
        raise HTTPException(status_code=400, detail="Invalid OAuth state") from exc

    if state_user_id != user.id:
        raise HTTPException(status_code=400, detail="OAuth state does not match current user")

    token = await GoogleOAuthService().exchange_code(code)
    account = await OAuthAccountService(session).upsert_google_account(user.id, token)
    return OAuthCallbackResult(provider="google", connected=True, expires_at=account.expires_at)

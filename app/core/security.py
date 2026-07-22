from cryptography.fernet import Fernet, InvalidToken

from app.core.config import get_settings


class TokenCipher:
    """Encrypt OAuth tokens at rest when a Fernet key is configured."""

    def __init__(self) -> None:
        key = get_settings().token_encryption_key.strip()
        self._fernet = Fernet(key.encode()) if key else None

    def encrypt(self, value: str | None) -> str | None:
        if value is None or self._fernet is None:
            return value
        return self._fernet.encrypt(value.encode()).decode()

    def decrypt(self, value: str | None) -> str | None:
        if value is None or self._fernet is None:
            return value
        try:
            return self._fernet.decrypt(value.encode()).decode()
        except InvalidToken as exc:
            raise ValueError("Stored token could not be decrypted") from exc

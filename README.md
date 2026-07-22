# YouTube OAuth Dashboard Demo

A small production-style FastAPI project demonstrating the most relevant integration patterns for a social-media analytics dashboard:

- Google OAuth 2.0 Authorization Code Flow
- Per-user external account linking
- Access and refresh token persistence
- Automatic access-token refresh
- Optional token encryption at rest
- YouTube Data API client abstraction
- Historical channel metric snapshots
- Mock OAuth/API mode for a zero-credential demo
- PostgreSQL + SQLAlchemy 2.0 async stack
- Docker Compose setup
- Async integration tests

No real API keys or production credentials are included.

## Architecture

```text
Browser
  -> GET /oauth/youtube/connect
  -> Google OAuth or local mock provider
  -> GET /oauth/youtube/callback
  -> exchange authorization code
  -> store access_token + refresh_token + expires_at

GET /youtube/channel
  -> validate token expiration
  -> refresh token automatically when needed
  -> call YouTube Data API

POST /youtube/sync
  -> fetch current channel statistics
  -> persist a historical ChannelSnapshot
```

## Quick start: mock mode

```bash
cp .env.example .env
docker compose up --build
```

Open Swagger UI at `http://localhost:8000/docs`.

Recommended flow:

1. Open `GET /oauth/youtube/connect` in the browser.
2. In mock mode the app simulates OAuth consent and redirects to the callback.
3. Call `GET /youtube/channel` to read demo channel statistics.
4. Call `POST /youtube/sync` to persist a historical snapshot.

The demo uses a built-in user (`demo@example.com`) to keep the repository focused on OAuth and third-party API integration rather than application authentication.

## Real Google OAuth mode

Set:

```env
OAUTH_MOCK_MODE=false
GOOGLE_CLIENT_ID=your_client_id
GOOGLE_CLIENT_SECRET=your_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/oauth/youtube/callback
```

Create OAuth credentials in Google Cloud and configure the same redirect URI. The repository intentionally contains only `.env.example`.

## Token refresh strategy

Before each authenticated YouTube API request, `YouTubeClient` compares `expires_at` with the current UTC time. If the access token has expired, it uses the stored refresh token to request a new access token, updates the database, and then continues the API request.

In a real deployment, OAuth tokens should be encrypted at rest. This project supports optional Fernet encryption through `TOKEN_ENCRYPTION_KEY`.

Generate a key locally:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Then place it in `.env`.

## Recurring data collection

The `POST /youtube/sync` endpoint demonstrates one iteration of a recurring collection job. In production it can be called by:

- cron
- APScheduler
- Celery Beat
- a cloud scheduler
- Kubernetes CronJob

The important boundary is kept explicit: `YouTubeSyncService.sync_account()` is independent from HTTP routing and can be invoked by either an API endpoint or a scheduled worker.

## Database models

### User
Represents an application user/client.

### OAuthAccount
Stores the linked external provider account and its OAuth credentials.

### ChannelSnapshot
Stores historical YouTube channel metrics:

- subscriber count
- total view count
- video count
- collection timestamp

This is the basis for historical comparisons and weekly reporting.

## Tests

```bash
pytest -q
```

Tests use in-memory SQLite and mock OAuth/API behavior, so no external credentials are required.

## Example application statement

> I built a FastAPI-based integration with the YouTube Data API using Google's OAuth 2.0 Authorization Code Flow. The system supports connecting individual user accounts, exchanging authorization codes for access and refresh tokens, storing OAuth credentials, checking token expiration before API calls, and automatically refreshing expired access tokens using the stored refresh token. I separated the OAuth provider and YouTube API client into dedicated integration layers, and implemented a recurring-sync service that stores historical channel metrics in the database. The same architecture can be extended to Meta or other OAuth-based providers.

## Scope

This repository is intentionally small. It is an integration-focused demo, not a complete social-media analytics product. It demonstrates the architecture needed to add additional providers, background scheduling, reporting, and a frontend dashboard.

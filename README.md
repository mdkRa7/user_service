# user_service

User service for the Sweet Story / Torty pastry shop: registration, sign-in, JWT in cookies, email verification, and profile. Written in FastAPI. Works together with `shop_service` and the Next.js frontend.

## Features

- Registration with password hashing (Argon2)
- Email verification via a 6-digit code (can be disabled)
- Sign-in, sign-out, and token refresh: JWT (RS256) in `httpOnly` cookies
- Roles `user` and `admin`; the role is embedded in the JWT
- Rate limits for sign-in, registration, and verification (slowapi + Redis)
- Daily email quota and a demo mode without real email
- Database migrations via Alembic

## Stack

Python 3.13 · FastAPI · SQLAlchemy 2 (async) + asyncpg · PostgreSQL · Redis · Alembic · PyJWT · Poetry · Docker

## Structure

```
app/
  main.py                     application entry point
  api/v1/endpoints/           auth, user, healthcheck
  core/                       config, security (JWT), limiter, captcha
  domain/                     services and role enum
  infrastructure/             DB (models, crud), Redis and email clients
  schemas/                    Pydantic schemas
alembic/                      migrations
keys/                         JWT keys (not committed to Git)
Dockerfile, docker-compose.yaml
```

## API

All routes start with `/v1`.

| Method | Path | Description |
|---|---|---|
| GET | `/v1/healthcheck` | Checks that the service is alive |
| POST | `/v1/auth/register` | Registration. With email verification enabled, returns `verification_required: true` |
| POST | `/v1/auth/verify-email` | Verification code confirmation (if enabled) |
| POST | `/v1/auth/login` | Sign-in; sets the `access_token` and `refresh_token` cookies |
| POST | `/v1/auth/refresh` | Refreshes tokens using `refresh_token` |
| POST | `/v1/auth/logout` | Sign-out; deletes cookies |
| GET | `/v1/user/me` | Current user (id, email, role) |

Interactive documentation: `/docs` (Swagger).

## Local setup with Docker

1. Create JWT keys (`keys/` is not tracked in Git):

   ```bash
   mkdir keys
   openssl genrsa -out keys/private.pem 2048
   openssl rsa -in keys/private.pem -pubout -out keys/public.pem
   ```

2. Copy the template and fill it in:

   ```bash
   cp .env.docker.template .env.docker
   ```

3. Start the service with Postgres and Redis:

   ```bash
   docker compose up -d --build
   docker compose exec app alembic upgrade head
   ```

4. Verification:

   ```bash
   curl http://127.0.0.1:8005/v1/healthcheck
   ```

Local ports: service — `8005`, Postgres — `5436`, Redis — `6379`.

## Local setup without Docker

```bash
poetry install
cp .env.template .env      # fill in the values
cd app
alembic upgrade head       # from the project root where alembic.ini is located
uvicorn main:app --reload --port 8005
```

## Environment variables

All variables are prefixed with `CONFIG__`; nesting is set via `__`.

| Variable | Description |
|---|---|
| `CONFIG__DB__URL` | PostgreSQL connection string, format `postgresql+asyncpg://user:pass@host:5432/db` |
| `CONFIG__REDIS__URL` | Redis URL: `redis://...` or `rediss://...` (with TLS) |
| `CONFIG__JWT__PRIVATE_KEY_PATH` | Path to the private key (relative to the project root or absolute) |
| `CONFIG__JWT__PUBLIC_KEY_PATH` | Path to the public key |
| `CONFIG__AUTH__EMAIL_VERIFICATION` | `true` — email code, `false` — the account is created immediately |
| `CONFIG__DEMO__ENABLED` | `true` — emails are not sent, the code is fixed |
| `CONFIG__DEMO__CODE` | Fixed code in demo mode |
| `CONFIG__DEMO__FALLBACK_ON_QUOTA` | When the daily email quota is exhausted, return the demo code instead of an error |
| `CONFIG__MAIL__PROVIDER` | `smtp` or `mailtrap_api` |
| `CONFIG__MAIL__USERNAME`, `CONFIG__MAIL__PASSWORD` | SMTP credentials |
| `CONFIG__MAIL__API_TOKEN` | Token for `mailtrap_api` |
| `CONFIG__MAIL__DAILY_LIMIT` | Daily email quota (default 120) |
| `CONFIG__COOKIE__SECURE` | `true` on HTTPS (required in production) |
| `CONFIG__COOKIE__SAMESITE` | `lax` (default) |
| `CONFIG__CORS__ORIGINS` | Comma-separated list of origins; needed only if the frontend calls the API directly |
| `CONFIG__TURNSTILE__ENABLED`, `CONFIG__TURNSTILE__SECRET` | Cloudflare captcha |

`.env`, `.env.docker`, and the `keys/` folder must not be committed to Git.

## Redis

Redis is used as a cache and store:
- rate-limit counters (shared across all processes and survive restarts);
- email verification codes;
- daily email quota.

The service will not start without Redis.

## Deployment (Northflank)

1. GitHub repository, code branch. In the Northflank project, create a **Combined service** built from the `Dockerfile`, with public HTTP port **8000**.
2. Database: PostgreSQL addon. In `CONFIG__DB__URL`, use the `postgresql+asyncpg://` driver. If the database requires TLS, add `?ssl=require`.
3. Redis: e.g., Upstash (`rediss://...`) or a Redis addon.
4. JWT keys are not included in the image. Add them as **Secret files** in the service or secret group and mount them at absolute paths, e.g. `/run/secrets/private.pem` and `/run/secrets/public.pem`, then set these paths in `CONFIG__JWT__PRIVATE_KEY_PATH` and `CONFIG__JWT__PUBLIC_KEY_PATH`.
5. For HTTPS, enable `CONFIG__COOKIE__SECURE=true`.
6. Run migrations once (a job with the command `alembic upgrade head`).
7. Check `https://<service-address>/v1/healthcheck`.

The public key is also required by `shop_service`: it verifies JWTs, while the private key is stored only here.

## How to assign an administrator

There is no endpoint for this; the role is changed in the database. After registering the desired user, run the SQL:

```sql
UPDATE users SET role = 'admin' WHERE email = 'admin@example.com';
```

The new role will be included in the token after the next sign-in.

## Security

- Passwords are stored only as Argon2 hashes.
- Tokens are stored in `httpOnly` cookies; JavaScript on the page cannot access them.
- The private JWT key and `.env*` files are not stored in Git.
- Rate limits determine the client IP behind a proxy from the `cf-connecting-ip`, `x-real-ip`, and `x-forwarded-for` headers, so the service must not be exposed to the internet bypassing the proxy without validation.

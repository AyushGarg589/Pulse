# Backend

## JWT configuration

The backend loads `JWT_SECRET_KEY` from `Backend/.env` for local development.
Create that file once from PowerShell while in the `Backend` directory:

```powershell
if (-not (Test-Path .env)) {
    python -c "from pathlib import Path; import secrets; Path('.env').write_text('JWT_SECRET_KEY=' + secrets.token_urlsafe(32) + '\n', encoding='utf-8')"
}
```

Then start the server as usual; it reads the same key on every start. The
application refuses to start if the key is missing or shorter than 32 bytes.
An environment variable already set by the operating system or deployment
takes precedence over the local `.env` file.

The `.env` file is ignored by Git. Do not commit the key; configure it using
your deployment's secret manager instead. Rotating the key invalidates all
existing access tokens, so users will need to log in again.

Protected routes identify the user from the verified JWT `sub` claim. A
separately supplied email does not change the token identity; anyone who has a
valid bearer token can act as the user represented by that token until it
expires or the signing key is rotated.
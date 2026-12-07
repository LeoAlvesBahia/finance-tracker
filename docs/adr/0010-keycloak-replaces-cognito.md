# 0010. Keycloak replaces Amazon Cognito

- **Status:** Accepted
- **Date:** 2026-12-07

## Context

This is an open-source project: anyone who clones it should be able to run the whole system with `docker compose up`. With [0008](0008-cognito-replaces-identity.md) that isn't possible, because running household needs an AWS account and a Cognito user pool created by hand. Cognito's sign-in pages also send `Cross-Origin-Opener-Policy: same-origin`, so FastAPI's `/docs` can't sign in with them.

What 0007 and 0008 got right still holds: household and ledger verify each request locally with the provider's public keys, without calling it every time.

## Alternatives considered

- Keep Cognito and document how to create a user pool. Everyone who clones the project would need an AWS account first.
- Keycloak for local runs and Cognito once deployed to AWS. Household and ledger would need token rules, settings and docs for two providers.
- A local mode that skips the token check. Easy to run, but the code would carry an unchecked path, and local runs would stop matching production.

## Decision

Keycloak, the open-source identity server, handles registration, login and token signing: locally in Docker Compose now, and in AWS when the project is deployed. The repo holds the `finance-tracker` realm as a file that Keycloak imports at startup, with the app client and a test user for local use only.

Household and ledger accept only Keycloak access tokens, sent in the `Authorization: Bearer` header. The same token works for both. Each service fetches the realm's public keys from `<issuer>/protocol/openid-connect/certs`, caches them, fetches them again when it sees an unknown `kid`, and verifies every token locally. A token is rejected unless:

- its signature checks out with one of those keys
- `exp` is in the future
- `iss` is our realm: `<keycloak-url>/realms/finance-tracker`
- `aud` contains the service's name, `household` or `ledger`, which audience mappers in the realm add to access tokens. ID tokens carry the app client in `aud` instead, so they're rejected.

The user id is the token's `sub` claim. Access tokens last 5 minutes, Keycloak's default. Keycloak's hostname is set to its full URL, so every token has the same `iss` whether it was requested from the browser or from inside Docker.

## Consequences

`docker compose up` runs the whole system offline, with no account anywhere. The token check gets simpler: PyJWT checks `aud` itself, and the `client_id` and `token_use` checks from 0008 go away. Tests don't change: they still sign their own tokens.

Production gets harder. Once deployed, we run Keycloak's database, HTTPS and upgrades ourselves, the cost 0008 avoided. This gets revisited when the deployment is prepared ([0006](0006-aws-over-gcp.md)). The refresh token settings from 0008 (5 days, with rotation) aren't carried over, because no client uses refresh tokens yet. They get decided with the first real client.

Revocation is still not immediate: an access token keeps passing the local check until it expires, now within 5 minutes.

The test user's password is in the repo. It only exists in the local realm. The Cognito user pool is deleted once household uses Keycloak.

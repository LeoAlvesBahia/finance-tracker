# 0008. Amazon Cognito replaces the hand-built identity service

- **Status:** Superseded by [0010](0010-keycloak-replaces-cognito.md)
- **Date:** 2026-12-06

## Context

In [0007](0007-service-trust.md), our own identity service registers users, checks passwords and signs JWTs with its own private key. It was built to learn how an identity provider works, and it works: registration, login and a JWKS endpoint, with tests. But identity is commodity infrastructure. Keeping it means owning password storage, key rotation, refresh tokens, revocation, account recovery and, later, social login, none of which is what this project is about. Companies normally use a managed identity provider, and this project should show how that's done. The project already targets AWS (see [0006](0006-aws-over-gcp.md)).

What 0007 got right still holds: household and ledger must verify each request locally, without calling an identity service every time.

## Alternatives considered

- Keep the hand-built identity service and add refresh tokens, revocation and key rotation. The most work, spent building by hand what every managed provider already offers.
- Keycloak, the open-source identity server, run in Docker Compose. Standard OpenID Connect and it works offline, but it's self-hosted: in production we would run its database, HTTPS and upgrades ourselves, and it doesn't connect to the AWS work planned in 0006.
- Auth0, a managed service. Easy to start with, but it adds a second cloud vendor next to AWS for no gain.

## Decision

An Amazon Cognito user pool handles registration, login and token signing. Clients sign in with Cognito directly; our services never see a password. The hand-built identity service is removed, and its last version stays in git under the tag `hand-built-identity`.

Household and ledger accept only Cognito access tokens, sent in the `Authorization: Bearer` header. The same token works for both services. Each service fetches the user pool's public keys from `https://cognito-idp.<region>.amazonaws.com/<userPoolId>/.well-known/jwks.json`, caches them, fetches them again when it sees an unknown `kid`, and verifies every token locally. A token is rejected unless:

- its signature checks out with one of those keys
- `exp` is in the future
- `iss` is our user pool: `https://cognito-idp.<region>.amazonaws.com/<userPoolId>`
- `client_id` is our app client id (Cognito access tokens carry `client_id` instead of `aud`)
- `token_use` is `access`, so ID tokens are rejected

The user id is the token's `sub` claim. The household id stays out of the token, for the reason given in [0004](0004-synchronous-call-then-events.md). Access tokens last 15 minutes and refresh tokens 5 days, with refresh token rotation on.

## Consequences

We no longer store passwords, hold a private key or rotate keys: AWS does. Refresh tokens, sign-out and, later, login with Google come from Cognito instead of being built. Cognito is free up to 10,000 monthly active users, far above what this project needs. Household and ledger only need the issuer URL and the app client id, so changing provider later would mostly be configuration on their side.

Revocation is still not immediate. Signing out or revoking a refresh token stops new tokens from being issued, but an access token that already exists keeps passing the local check until it expires. The 15-minute lifetime keeps that window short. If an operation ever needs more, it can check the token with Cognito instead of only locally, as AWS suggests.

Running the whole system now needs internet and an AWS account, where the user pool is created and configured. Tests don't: household and ledger tests sign their own tokens with a test key. The login side is specific to Cognito; the verification side is standard OpenID Connect.

# Amazon Cognito

Users sign in with an Amazon Cognito user pool, and household and ledger accept its access tokens ([ADR 0008](adr/0008-cognito-replaces-identity.md)). This page lists every setting, so the pool can be recreated, and shows how to get a token during development.

The pool was created by hand in the AWS console. If it's ever managed with Terraform, this page is the spec to follow.

## Where it lives

| | |
| --- | --- |
| Region | `us-east-2` (Ohio). On AWS's free account plan, the project can only use this region. |
| User pool | `finance-tracker`. Its id is on the pool's **Overview** page in the AWS console. |
| Feature plan | Essentials, which refresh token rotation needs |
| Issuer (`iss`) | `https://cognito-idp.us-east-2.amazonaws.com/<user-pool-id>` |
| Public keys (JWKS) | `https://cognito-idp.us-east-2.amazonaws.com/<user-pool-id>/.well-known/jwks.json` |
| App client | `finance-tracker`. Its id is under **App clients** in the AWS console. |

These ids aren't secrets: they appear inside every token. They're kept out of this public repo anyway, and code reads them from configuration.

## User pool settings

| Setting | Value | Why |
| --- | --- | --- |
| Sign-in identifier | Email | Can't be changed after the pool is created |
| Required attributes | Email only | Can't be changed after the pool is created, so nothing else is required |
| Self-registration | Off | An admin creates users until there's a real sign-up flow |
| Tag | `project = finance-tracker` | Shows the project's usage in billing |

## App client settings

| Setting | Value | Why |
| --- | --- | --- |
| Application type | Single-page application | A public client, with no client secret: the terminal and the browser can't keep one |
| Authentication flows | Choice-based sign-in, username and password (`ALLOW_USER_PASSWORD_AUTH`), SRP | Username and password is for the terminal sign-in below |
| `ALLOW_REFRESH_TOKEN_AUTH` | Off | Required for refresh token rotation. Refreshing still works, through `GetTokensFromRefreshToken` or the `/oauth2/token` endpoint. |
| Access token | 15 minutes | ADR 0008 |
| ID token | 60 minutes | Household and ledger reject ID tokens |
| Refresh token | 5 days | ADR 0008 |
| Refresh token rotation | On, with a 10-second grace period | Each refresh returns a new refresh token, and the old one stops working |
| Token revocation | On | Signing out revokes the refresh token |
| Prevent user existence errors | On | An unknown email and a wrong password get the same error |
| Callback URL | `http://localhost:8000/docs/oauth2-redirect` | Unused: Cognito's sign-in pages block the `/docs` popup |
| OAuth grant type | Authorization code | |

## Getting a token in development

You need the [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) and `jq`. No AWS credentials are needed: these calls run with `--no-sign-request`.

Run all the commands below in the same terminal, because the variables only exist there. The answers contain tokens: don't paste them anywhere public.

First, set the app client id (from **App clients** in the AWS console):

```sh
read -rp "App client id: " COGNITO_CLIENT_ID
```

### Create a user

In the AWS console: Cognito, the `finance-tracker` user pool, **Users**, **Create user**. Don't send an invitation, mark the email address as verified, and set a temporary password. The user chooses a new password at the first sign-in.

### Sign in

```sh
read -rp "Email: " EMAIL
read -rsp "Password: " PW; echo
RESP=$(aws cognito-idp initiate-auth \
  --region us-east-2 --no-sign-request \
  --client-id "$COGNITO_CLIENT_ID" \
  --auth-flow USER_PASSWORD_AUTH \
  --auth-parameters "$(jq -n --arg u "$EMAIL" --arg p "$PW" '{USERNAME: $u, PASSWORD: $p}')")
echo "$RESP"
```

`read -s` keeps the password off the screen and out of the shell history.

### First sign-in: choose a new password

A user with a temporary password gets the challenge `NEW_PASSWORD_REQUIRED` instead of tokens. Answer it within 3 minutes:

```sh
read -rsp "New password: " NEWPW; echo
RESP=$(aws cognito-idp respond-to-auth-challenge \
  --region us-east-2 --no-sign-request \
  --client-id "$COGNITO_CLIENT_ID" \
  --challenge-name NEW_PASSWORD_REQUIRED \
  --session "$(echo "$RESP" | jq -r .Session)" \
  --challenge-responses "$(jq -n --arg u "$EMAIL" --arg p "$NEWPW" '{USERNAME: $u, NEW_PASSWORD: $p}')")
echo "$RESP"
```

### Read the access token

```sh
echo "$RESP" | jq -r .AuthenticationResult.AccessToken | cut -d. -f2 \
  | jq -R 'gsub("-";"+") | gsub("_";"/") | . + ("=" * ((4 - length % 4) % 4)) | @base64d | fromjson | . + {lifetime_minutes: ((.exp - .iat) / 60)}'
```

This shows the claims household and ledger check: `token_use` (`access`), `iss`, `client_id`, `exp`, and `sub`, the user id.

### Refresh the tokens

```sh
RESP=$(aws cognito-idp get-tokens-from-refresh-token \
  --region us-east-2 --no-sign-request \
  --client-id "$COGNITO_CLIENT_ID" \
  --refresh-token "$(echo "$RESP" | jq -r .AuthenticationResult.RefreshToken)")
echo "$RESP"
```

With rotation on, the answer includes a new refresh token, and the old one stops working 10 seconds later.
Using an old one again returns `RefreshTokenReuseException`, and the newer refresh token keeps working.

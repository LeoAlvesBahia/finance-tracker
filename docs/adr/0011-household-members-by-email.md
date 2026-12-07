# 0011. Household members by email, one household per user

- **Status:** Accepted
- **Date:** 2026-12-07

## Context

The [v0 overview](../overview.md) says a member adds the other member directly by their email, and that each user belongs to at most one household, enforced as a validation so several households can come later without a migration.

household only knows the caller from the access token: `sub`, and `email` when it's verified ([0010](0010-keycloak-replaces-cognito.md)). It can't look up another person's account by email, and the person being added may not have an account yet, or may never create one. A validation that checks "not in a household yet" and then saves also lets two requests at the same moment both pass, putting one user in two households.

## Alternatives considered

- Ask Keycloak's admin API for the user behind an email. It needs a client secret and a call to Keycloak on every add, ties household to Keycloak's own API, and still can't add someone without an account.
- Only allow adding people who already used finance-tracker. That blocks adding someone who signs up later, or never.
- Keep the one-household rule as a validation and lock each user while checking. Every place that adds a membership must remember the lock.

## Decision

A membership links a household to an email, and to a user id once that person uses finance-tracker. Adding a member needs only their email. Someone who never signs up stays a member by email, without a login. When a request's token has a verified `email` that matches a membership without a user id, household fills in that token's `sub`. Emails are stored in lowercase, and unverified emails never link.

In v0 each user belongs to at most one household. PostgreSQL enforces it with two unique rules on memberships: one on the user id and one on the email. When two requests collide, the database rejects the second, and household answers that the person is already in a household.

## Consequences

Members can be added before they sign up, or without ever signing up, with no secrets and no calls to Keycloak. Nobody is told they were added: there's no invitation email in v0. Sending one later builds on the same membership.

Allowing several households later means replacing the two unique rules with "unique per household and user" and "unique per household and email", a small migration, plus the code that assumes one household.

A typo in the email creates a member nobody will ever claim.

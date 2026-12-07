# Architecture Decision Records

Each ADR records an architecture decision: the context, what was decided, and the consequences. Use the [template](0000-template.md) and number sequentially.

## Possible statuses

- **Proposed**: under discussion
- **Accepted**: in effect
- **Superseded**: replaced by a newer ADR, which must be referenced

## Index

| No. | Title | Status |
| --- | --- | --- |
| [0001](0001-monorepo.md) | Monorepo | Accepted |
| [0002](0002-database-per-service.md) | One database per service | Accepted |
| [0003](0003-ledger-owns-accounts-and-transactions.md) | Accounts and transactions together in the ledger | Accepted |
| [0004](0004-synchronous-call-then-events.md) | Synchronous call now, events later | Accepted |
| [0005](0005-kafka-over-rabbitmq.md) | Kafka instead of RabbitMQ | Accepted |
| [0006](0006-aws-over-gcp.md) | AWS instead of GCP | Accepted |
| [0007](0007-service-trust.md) | Services trust a JWT signed by identity with an asymmetric key | Superseded by [0008](0008-cognito-replaces-identity.md) |
| [0008](0008-cognito-replaces-identity.md) | Amazon Cognito replaces the hand-built identity service | Superseded by [0010](0010-keycloak-replaces-cognito.md) |
| [0009](0009-agpl-and-commercial-license.md) | AGPL-3.0 with a commercial license option | Accepted |
| [0010](0010-keycloak-replaces-cognito.md) | Keycloak replaces Amazon Cognito | Accepted |
| [0011](0011-household-members-by-email.md) | Household members by email, one household per user | Accepted |

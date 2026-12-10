# v0 overview

## What a user can do

v0 is the MVP. It's done when these five flows work end to end with `docker compose up`, through a very simple web page, from any device on the same local network.

1. **Sign in.** I sign in, and the app knows who I am.
2. **Share a household.** I create a household and add my partner by email. When my partner signs in, they're in it.
3. **Create accounts.** A personal account that only I see, or a shared account that both of us see.
4. **Record transactions.** On an account I can see: an amount in R$, a date, a category from a fixed list, and a description.
5. **See the month.** My summary shows my personal accounts plus our shared ones. The household summary shows only shared accounts.

Nothing gets built unless one of these flows needs it.

## Behavior

- A user exists on their own and controls their own finances. No household is required.
- A household is optional: it's a group with members. Creating a household creates no accounts, and a household can have zero shared accounts.
- A membership links a household to an email, and to a user once that person uses finance-tracker ([ADR 0011](adr/0011-household-members-by-email.md)). In v0, each user can belong to at most one household, enforced by the database. Allowing several later means replacing that rule, a small migration.
- A household is created by a member, who adds the other member directly by their email. The other person doesn't need an account: they become a member by email, and household links their account when they first use finance-tracker with that verified email. There's no invite/accept flow. There are no roles (admin/member) in v0, every member is equal.
- An account has exactly one owner: a user (personal account, visible only to them) or a household (shared account, visible and postable by every member). No credit cards in v0.
- A transaction inherits its account's visibility. It never has a rule of its own.
- Visibility rule: a user can see an account if they own it, or if the owner is the household they belong to. The other member has no way of knowing a personal account exists.
- Categories: a fixed list, the same for every user. Customization comes later.
- Monthly summaries: the household summary shows only shared accounts. "My summary" shows my personal accounts plus my household's shared accounts. Private accounts never enter the household total, so they can't leak by deduction.
- Data entry: manual only, to start.
- No transfers between accounts in v0, so balances are approximate whenever money actually moves between accounts in real life. This is the first increment planned after the basics.
- Single currency (BRL), values always in integer cents.
- Expected users: two, within a single household, to start. Nothing in the model limits it to that number.

## Out of scope for v0

- API gateway
- Schema registry (Avro/Protobuf), starting instead with a versioned JSON envelope
- Redis
- Custom categories
- Credit cards
- Transfers between accounts
- Household invite/accept flow and roles (admin/member)
- Running anywhere other than the local network
- Anything that only matters with more than two people

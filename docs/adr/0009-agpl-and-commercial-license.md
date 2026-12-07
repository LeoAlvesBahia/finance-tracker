# 0009. AGPL-3.0 with a commercial license option

- **Status:** Accepted
- **Date:** 2026-12-07

## Context

The project was published under the MIT license. The goal is to keep it open source while keeping the option to make money from it: selling commercial licenses, or selling the project itself to a company. Under MIT, anyone can take the code, change it, sell it or run it as a hosted service without giving anything back, so the copyright holder has nothing to offer that isn't already free. This is a web application, so running a changed copy as a service is the main way someone would use it commercially.

## Alternatives considered

- Keep MIT, or another permissive license such as Apache 2.0. The most users, but no leverage: money could only come from support or hosting, which works for a company the size of Red Hat, not for one person.
- GPL 3.0 or MPL 2.0. Copyleft, but GPL only requires sharing code when the software is distributed, and running it on a server isn't distribution. MPL only covers changes to our own files.
- A source-available license: FSL (each version becomes Apache 2.0 or MIT after two years), BSL 1.1, SSPL or the Elastic License. Stronger protection, but not open source. Projects that moved to them met backlash and forks (Terraform and OpenTofu), and Redis and Elasticsearch later added AGPL as an option.

## Decision

The project is licensed under the GNU Affero General Public License v3.0 (AGPL-3.0). Anyone can use, change, share and host it. Whoever changes it and lets users interact with the changed version over a network must offer those users its source code under the same license. Anyone who doesn't want those terms, for example to build a closed-source product on it, can buy a commercial license from the copyright holder.

Before accepting code from anyone else, the project adds a Contributor License Agreement, so that code can be included in commercial licenses too.

## Consequences

Using, sharing and hosting the project stays free, and the copyright holder keeps something to sell: commercial licenses, or the whole project. Some companies don't allow AGPL software at all (Google, for one), so fewer companies will adopt it. Versions already published under MIT stay under MIT for whoever has them; that covers the docs so far and the removed identity service at the tag `hand-built-identity`. Before any money changes hands, a lawyer needs to write the commercial license and check Brazilian law and how copyright applies to AI-assisted code.

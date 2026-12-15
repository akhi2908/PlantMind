# Part 5: hosting PlantMind online

Status: draft, deferred (2026-12-15) until the provider and domain are chosen. Open decisions are marked **Decide**.

## What runs

One server, Docker Compose, profile `live`. These are the same services as the local stack:

| Service | Role | Exposed |
| --- | --- | --- |
| `caddy` | HTTPS (automatic certificates), security headers, reverse proxy to `web` | 80, 443 |
| `web` | Next.js front end. The browser talks only to this origin; `/api` is rewritten to `api` | internal |
| `api` | Agent API (FastAPI) | internal |
| `simulator` | ProcessSimulator live mode with PlantMind's writer and inbox. Output folder on volume `simdata` | none |
| `analytics` | Incremental analytics every 10 minutes | none |
| `agents` | Unattended plant agents, $3 a day | none |
| `db` | Postgres with TimescaleDB and pgvector, volume `pgdata` | none (no published port) |

Only the live database (`plantmind_live`) is hosted. There is no batch demo database: replay runs over the live history (6-month backfill, then 12 months raw plus hourly averages).

## Access

- **Sign-up is invite-only.** In Clerk, set the sign-up mode to *Restricted* and invite people by email. This caps LLM spend to people we know.
- **Clerk production instance.** Add the domain to Clerk; it gives `pk_live_` and `sk_live_` keys and asks for DNS records. `CLERK_AUTHORIZED_PARTIES` is set to `https://<domain>`.
- **Roles.** `approver` is set by hand in Clerk user public metadata; everyone else is `visitor`. The session token template (`{"metadata": "{{user.public_metadata}}"}`) is needed in the production instance too.
- **Spend caps** are already in the database ledger: $2 per user per day for chat, $3 per day for the plant agents.

## Sizing

Measured locally on the live stack:
- At peak, analytics uses about 1 CPU and 1.8 GB of RAM, the database about 2 GB, and the simulator one CPU during the backfill.
- The database holds about 17 MB per simulated day before compression, so 6 months is about 3 GB raw. Chunks are compressed after 7 days.

Recommended: **4 vCPU, 8 GB RAM, 80 GB SSD**, with a daily volume snapshot or backup.

**Decide: provider.**

| Option | About | Notes |
| --- | --- | --- |
| Hetzner Cloud CPX31 (4 vCPU, 8 GB) | €15 a month | Cheapest; EU or US regions |
| DigitalOcean (4 vCPU, 8 GB) | $48 a month | Simple; managed snapshots |
| AWS Lightsail (2 vCPU, 8 GB) or EC2 t3.large | $40 to 60 a month | Fits a company AWS account |

My recommendation is Hetzner CPX31, unless the demo has to live in a company cloud account.

**Decide: domain.** For example `plantmind.<your domain>`. It needs an A record to the server and Clerk's DNS records.

## Deploy

1. **Images.** GitHub Actions builds `plantmind-app`, `plantmind-web` and `plantmind-simulator` on a tag and pushes them to GHCR. The simulator image needs the pinned ProcessSimulator tags, so CI checks out that repo with a read-only deploy key. Until CI exists, build on the server from both repos.
2. **Server.** Docker and Compose, a firewall allowing only 22, 80 and 443, SSH by key only, and unattended security upgrades.
3. **Secrets.** A `.env` on the server (mode 600) with `ANTHROPIC_API_KEY`, the Clerk live keys and a strong Postgres password. The database password stops being `plantmind`. Never committed.
4. **First start.** `docker compose --profile live up -d`. The backfill builds about 6 months of history, which took about 95 minutes measured locally. Analytics and agents catch up on their own.
5. **Upgrades.**
   - For PlantMind: pull the new images, then `up -d`.
   - For the simulator: `docker compose --profile live run --rm simulator --upgrade`, then `up -d`. History is kept.
6. **Backups.** A nightly `pg_dump` of `plantmind_live` to object storage (or provider snapshots). `simdata` is small and is backed up with it: it holds the simulator's checkpoint, and PlantMind never reads it.

## Compose changes for the server

Done in `docker-compose.prod.yml` (an overlay, so local use is unchanged) and `docker/Caddyfile`:
- adds `caddy` (`caddy:2`) for `PLANTMIND_DOMAIN`;
- drops the published ports of `db`, `api` and `web`, so only Caddy is reachable;
- reads `POSTGRES_PASSWORD` from `.env`;
- sets `CLERK_AUTHORIZED_PARTIES` to `https://<domain>`.

There is no per-IP rate limit, because stock Caddy has none. Invite-only sign-up and the per-user daily budget bound the cost; add a limiter later if needed.

Run: `docker compose -f docker-compose.yml -f docker-compose.prod.yml --profile live up -d`.

## Done when

- `https://<domain>` serves the app with a valid certificate, and an invited user can sign in.
- A visitor sees the live plant; the tour's four moments work on live data.
- An approver's approved setpoint change reaches the plant, and the approvals page shows the plant's result.
- After a server reboot, everything comes back on its own and the history is kept.

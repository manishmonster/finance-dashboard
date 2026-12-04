# Deployment (home server + Cloudflare Tunnel)

This is how the live demo runs. Three containers (Postgres, FastAPI, Nginx serving the
React build) start from `docker-compose.prod.yml`. Only Nginx is reachable from outside,
through a Cloudflare Tunnel, so no router ports are opened.

```
Browser ──HTTPS──> Cloudflare ──Tunnel──> 127.0.0.1:8081 (Nginx)
                                             ├─ /        React build (static files)
                                             └─ /api/    FastAPI ──> PostgreSQL
```

## 1. Set up on the server

```bash
git clone https://github.com/manishmonster/finance-dashboard.git 
cd finance-dashboard
cp .env.prod.example .env
nano .env          # set POSTGRES_PASSWORD and SECRET_KEY (openssl rand -hex 32)
docker compose -f docker-compose.prod.yml up -d --build
```

Create the tables and load the demo data:

```bash
docker compose -f docker-compose.prod.yml exec api alembic upgrade head
docker compose -f docker-compose.prod.yml exec api python -m app.seed
```

Check it locally on the server before exposing it:

```bash
curl http://127.0.0.1:8081/api/health      # {"status":"ok"}
```

Then open http://127.0.0.1:8081 and log in with `demo@example.com` / `demo-password-123`.

If port 8081 is already used on your server, change it in `docker-compose.prod.yml`.

## 2. Publish it with Cloudflare Tunnel

Add a **public hostname** to your existing tunnel (for example `finance.your-domain.com`)
and point its service at the web container:

- **cloudflared runs directly on the host:** service `HTTP`, URL `localhost:8081`.
- **cloudflared runs in a Docker container:** put it on the demo's Docker network and use
  `http://web:80`. In the cloudflared compose file:

  ```yaml
  services:
    cloudflared:
      networks: [finance]
  networks:
    finance:
      external: true
      name: finance-demo_default
  ```

Make sure no Cloudflare Access policy covers this hostname, or visitors will hit a login
wall before they reach the app.

## 3. Keep it healthy

Add two cron jobs (`crontab -e`). Adjust the path.

```cron
# 03:00 backup, 03:30 reset the demo data so visitors' changes don't pile up
0 3 * * *  /home/you/finance-dashboard/scripts/backup.sh >> /home/you/finance-dashboard/backups/backup.log 2>&1
30 3 * * * cd /home/you/finance-dashboard && docker compose -f docker-compose.prod.yml exec -T api python -m app.seed
```

Restore a backup if needed:

```bash
gunzip -c backups/finance-YYYY-MM-DD.sql.gz | \
  docker compose -f docker-compose.prod.yml exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB"'
```

Add a check for the public URL to your dashboard (for example a Glance monitor widget or
Uptime Kuma) so you notice when the demo is down.

## 4. Update after code changes

```bash
git pull
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml exec api alembic upgrade head   # only if there are new migrations
```

## Security notes

- `ALLOW_REGISTRATION=false`: the public can only use the demo account, whose data is reset every night.
- The database has no published port. The API is only reachable through Nginx.
- The demo runs in its own Docker project and network, separate from other services on the server.
- `SECRET_KEY` and the database password live only in `.env`, which is git-ignored.
- Consider a Cloudflare rate-limiting rule on `/api/auth/login`.

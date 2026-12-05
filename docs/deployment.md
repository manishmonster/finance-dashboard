# Deployment (home server + Nginx + Cloudflare Tunnel)
 
This is how the live demo runs. Three containers (Postgres, FastAPI, and Nginx serving the
React build) start from `docker-compose.prod.yml`. A separate Nginx reverse proxy on the
server routes the demo's hostname to them, and a Cloudflare Tunnel connects that proxy to
the internet, so no router ports are opened.
 
```
Browser ──HTTPS──> Cloudflare ──Tunnel──> Nginx reverse proxy ──> <server-ip>:70
                                                                     │  demo "web" container (Nginx)
                                                                     ├─ /       React build (static files)
                                                                     └─ /api/   FastAPI ──> PostgreSQL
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
curl http://127.0.0.1:70/api/health      # {"status":"ok"}
```
 
The demo's web container is published on port **70** (the `ports:` line in
`docker-compose.prod.yml`). If that port is taken on your server, change the number on the
left (`"70:80"`), and use the same number everywhere below.
 
## 2. Publish it
 
### 2a. Add a proxy host in Nginx Proxy Manager

Hosts → Proxy Hosts → Add Proxy Host:

- Domain Names: `finance.example.com`
- Scheme: `http`, Forward Hostname / IP: `<server-ip>`, Forward Port: `70`
- SSL tab: leave empty (Cloudflare provides HTTPS)

Nginx Proxy Manager runs in its own container, so it can't use `127.0.0.1` to reach the
demo. It connects to the server's address and the published port, which is why the compose
file publishes the web port on all interfaces (`"70:80"`).
 
### 2b. Add the hostname to the Cloudflare Tunnel
 
Add a **public hostname** (for example `finance.example.com`) to your existing tunnel, and
point it at the same service your other hostnames use, which is the reverse proxy. Cloudflare
provides HTTPS, so the proxy only needs port 80.
 
Make sure no Cloudflare Access policy covers this hostname, or visitors will hit a login wall
before they reach the app.
 
### 2c. Check it
 
Open `https://finance.example.com` and log in with `demo@example.com` / `demo-password-123`.
 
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
 
## Troubleshooting
 
| Symptom | Likely cause |
| --- | --- |
| `service "api" is not running` | A container crashed or never started. Check `docker compose -f docker-compose.prod.yml ps -a` and `logs api --tail 50`. |
| 502 from the public hostname | The reverse proxy can't reach the demo. Check that `proxy_pass` uses `<server-ip>:70` (not `127.0.0.1` or a container name) and that the port is published as `"70:80"`. |
| Login wall before the app | A Cloudflare Access policy covers the hostname. Exclude it. |
| `password authentication failed` | The database volume was created with a different password. If it holds nothing important, run `docker compose -f docker-compose.prod.yml down -v` and start again. |
| Registration says "disabled" | Expected. `ALLOW_REGISTRATION=false` on the demo, so use the demo login. |
 
## Security notes
 
- `ALLOW_REGISTRATION=false`: the public can only use the demo account, whose data is reset every night.
- The database and API have no published ports. They are only reachable through the demo's web container.
- The demo web port (70) is published on all interfaces, so any device on the home network can reach it. Don't forward it on the router, and note that Docker-published ports bypass `ufw` rules.
- The demo runs as its own Docker project with its own network, separate from other services on the server.
- `SECRET_KEY` and the database password live only in `.env`, which is git-ignored.
- Consider a Cloudflare rate-limiting rule on `/api/auth/login`.
 
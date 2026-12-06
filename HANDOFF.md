# Handover & Living Plan (`pc-manager`)

**Last Updated:** 2026-12-04  

---

## 1. Project Goal

A lightweight web app deployed on **TrueNAS SCALE** (Custom Docker App) to manage personal Linux (**CachyOS**) machines over **LAN and Tailscale VPN**:
- Check online status of registered devices (LAN + Tailscale)
- Wake-On-LAN (WOL)
- Create, save, and run scripts via SSH (app-stored scripts + remote scripts)
- SSH port-forwarding so `localhost`-only apps on remote PCs (e.g., Syncthing) are accessible from a client laptop via the NAS
- View/control `systemd` services
- Launch GUI apps in the target machine's **live desktop session** (visible to someone sitting at the display)
- View machine stats, running processes, and kill processes by PID or name
- Quick SFTP file explorer (browse, upload, download)
- Copy-paste terminal command fallbacks for complex tasks
- **Auth & RBAC:** LAN/VPN-only access, login auth, and role/group-based per-device, per-action permissions

---

## 2. Locked-In Architecture Decisions

1. **All targets are CachyOS (Linux / `systemd`):** No Windows/macOS abstraction needed.
2. **TrueNAS Host Network (`network_mode: host`):** Required so Layer 2 WOL UDP broadcasts leave Docker, and so the container shares the TrueNAS host's existing Tailscale routing (`100.x.y.z`).
3. **Slim Docker image:** Multi-stage build using `ghcr.io/astral-sh/uv:python3.12-bookworm-slim` -> `python:3.12-slim-bookworm`. Avoid Alpine (`musl` causes wheel build issues for `cryptography`/`asyncssh`).
4. **Auth & Permissions BEFORE SSH:**
   - Session cookies (`itsdangerous` + `pwdlib[argon2]`), NOT JWTs (HTMX sends cookies automatically; return `HX-Redirect: /login` on `401` for HTMX requests).
   - Role/group-based RBAC:
     - Roles bundle actions (e.g., `viewer`, `waker`, `operator`, `power_user`) — can live in a Python `dict`/`Enum`.
     - Assign roles per `(user_id, device_id)` and/or via `groups` (`user_groups`, `group_device_roles`).
     - `is_admin` flag bypasses per-device checks.
   - Defense-in-depth IP check optional (`RFC1918` + Tailscale `100.64.0.0/10`), alongside firewall/TrueNAS network isolation.
5. **Dedicated ports for SSH tunnels:** `asyncssh` binds `0.0.0.0:<nas_port>` -> remote `127.0.0.1:<app_port>` (track allocated ports in SQLite, e.g., `18000–18999`). Avoids subpath reverse-proxy issues on SPAs like Syncthing.
6. **GUI app launching over SSH:** Probe `systemctl --user show-environment` (with `XDG_RUNTIME_DIR=/run/user/$(id -u)`) or launch with `systemd-run --user` so `DISPLAY`/`WAYLAND_DISPLAY` are inherited and apps survive SSH disconnect.
7. **Template path anchoring:** `Path(__file__).resolve().parent.parent / "templates"` in `app/main.py`.

---

## 3. Current Progress

### Completed
- **Phase 0: Skeleton & Container Baseline**
  - `pyproject.toml`, `uv.lock`, `.python-version` (`3.12`)
  - `app/main.py`: FastAPI app with `GET /` (Jinja2), `GET /health`, `GET /items/{item_id}` (starter stub)
  - `templates/index.html`: Pico.css + HTMX + `Check Health` test button
  - `Dockerfile` (multi-stage `uv` + `python:3.12-slim-bookworm`) & `.dockerignore`
  - Docker image built and verified locally.

### Existing Files
- `app/main.py`
- `app/db.py`, `app/db_models.py` (SQLAlchemy 2.0 layer; `db/` dir holds `pc_manager.db`)
- `templates/index.html`
- `pyproject.toml`, `uv.lock`, `.python-version`
- `Dockerfile`, `.dockerignore`

---

## 4. Remaining Phases & Next Steps

### Phase 1: Device Registry, Status & Wake-On-LAN *(NEXT UP)*
1. ~~`uv add wakeonlan`~~ — done 2026-12-04.
2. Create `app/db.py` (SQLite via **SQLAlchemy 2.0** ORM, sync engine over built-in `sqlite3` driver, path from `DB_FILE_PATH` env var, `Base.metadata.create_all()` in FastAPI `lifespan`).
   - `devices` table: `id`, `name`, `lan_ip`, `tailscale_ip`, `mac_address`, `broadcast_ip`, `ssh_user`, `ssh_port`.
   - Decision (2026-12-04): ORM instead of raw `sqlite3` — schema grows to ~10 tables by Phase 1.5 (users/groups/RBAC). SQLAlchemy 2.0 chosen over SQLModel/Peewee/Tortoise. Sync engine + `check_same_thread=False` (FastAPI threadpool handles sync endpoints); Alembic deferred until first real schema change on a populated table.
   - Done 2026-12-06: `app/db.py` (engine, `SessionLocal`, `init_db`, `engine_close`, `get_db`; `DB_FILE_PATH` env var, default `<project>/db/pc_manager.db`) + `app/db_models.py` (`Base`, `Device` with the 8 planned columns). Round-trip insert/read verified. Outstanding nits: create `db/` dir in `init_db` (`DB_FILE_PATH.parent.mkdir`), normalize `DB_FILE_PATH` to `Path`, add `db/*.db` to `.gitignore`.
3. Create `app/network.py`:
   - Async TCP probe (`asyncio.open_connection(ip, ssh_port)` with `1.0s` timeout) for LAN + Tailscale via `asyncio.gather()`.
   - WOL sender (`wakeonlan.send_magic_packet`).
4. Wire CRUD + Wake + HTMX auto-refresh partial (`/devices/partial`) in `app/main.py` and `templates/`.

### Phase 1.5: Auth, Roles/Groups & LAN/VPN Guard *(Do before Phase 2)*
1. `uv add "pwdlib[argon2]" itsdangerous`
2. Add `users`, `groups`, `user_groups`, `user_device_roles`, `group_device_roles` tables.
3. Add `/login`, `/logout`, cookie session helper, and `require_permission(action)` FastAPI `Depends()`.
4. Add initial admin bootstrap via env vars (`ADMIN_USER`, `ADMIN_PASSWORD`) or CLI helper.

### Phase 2: SSH Core & Script Runner
1. `uv add asyncssh`
2. Mount/store dedicated SSH keypair in `/data/ssh`.
3. `scripts` table in SQLite; run ad-hoc, saved, and remote scripts via `conn.run()`.

### Phase 3: Stats, Processes, Services & GUI App Launcher
1. Probe CPU/RAM/disk/uptime over SSH.
2. List processes (`ps`) & kill by PID/name.
3. View/control `systemctl` units.
4. Launch GUI apps in active desktop session (`systemd-run --user` / `systemctl --user show-environment`).

### Phase 4: Quick File Explorer (SFTP)
1. Browse directories, `StreamingResponse` download, `UploadFile` upload over `asyncssh` SFTP.

### Phase 5: SSH Port Forwarding & Copy-Paste Helpers
1. Manage active `asyncssh.forward_local_port` tunnels on dedicated NAS ports.
2. Generate copy-paste `ssh -L` commands for laptop terminal.

### Phase 6: Hardening & TrueNAS SCALE Deployment
1. Persistent `/data` volume (SQLite DB + SSH keys), env vars for secrets/admin, TrueNAS Custom App setup with Host Network.

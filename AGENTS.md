# Project Instructions (`pc-manager`)

Read `HANDOFF.md` before doing anything. It tracks current progress, architecture decisions, and next steps.

## Critical Collaboration Rule: Learning Mode

- The user is building this project **as a learning opportunity**.
- **Do NOT jump ahead and implement whole features or edit project files unprompted.**
- Provide step-by-step guidance, explanations of *why*, small illustrative snippets, and pointers to docs—let the user write the code unless they explicitly ask you to implement something.

## Tech Stack & Environment

- **Language / Runtime:** Python `>=3.12` (managed via `uv`, `.python-version` = `3.12`)
- **Backend:** FastAPI + `uvicorn` + `sqlite3` (built-in)
- **Frontend:** Server-rendered Jinja2 + HTMX + Pico.css (no Node.js, no JS build step)
- **Planned Core Libraries:** `wakeonlan`, `pwdlib[argon2]`, `itsdangerous`, `asyncssh`
- **Container:** Multi-stage `Dockerfile` (`uv` builder -> `python:3.12-slim-bookworm` runtime)
- **Target Deployment:** TrueNAS SCALE Custom Docker App with **Host Network** (`network_mode: host`)
- **Target Managed Machines:** All Linux (**CachyOS**, Arch-based, `systemd`)

## Commands

- Run dev server: `uv run uvicorn app.main:app --reload`
- Add dependency: `uv add <package>`
- Build container: `docker build -t pc-manager .`
- Run container (with WOL/Tailscale host networking): `docker run --rm --network host pc-manager`

## Handover Hygiene (Mandatory After Every Step)

**ALWAYS update `HANDOFF.md` at the end of every turn where code, config, dependencies, or the plan changed**—do not wait to be asked:
1. Move finished items to **Completed** and update **Existing Files**.
2. Record any new architecture, schema, or dependency decisions.
3. Update **Next Up** with the exact next step.

# Repository Guidelines

## Project Structure & Module Organization

- `src/` — Electron + Vite + React/TypeScript UI.
- `captain/` — FastAPI backend (served via `main.py`).
- `blocks/` — Python block library with many `_test_.py` tests.
- `pkgs/flojoy/` — Python package used by the backend.
- `playwright-test/` — E2E tests (`*.spec.ts`).
- `docs/` — documentation site (pnpm-powered).
- `public/`, `scripts/`, `examples/` — static assets, helpers, samples.

## Build, Test, and Development Commands

- UI only: `pnpm dev` — run Electron/Vite dev server.
- Backend only: `pnpm backend` — run FastAPI via Poetry.
- Full app: `pnpm start-project` — run UI and backend together.
- Package app: `pnpm electron-package[:linux|:mac|:windows]` — build installers.
- E2E tests: `pnpm e2e` — run Playwright tests.
- Python tests: `poetry run pytest` — discover `*_test_.py` across repo.
- Lint/format TS: `pnpm lint`, `pnpm check`/`pnpm format`.
- Lint/format Py: `just lint`, `just format` (uses Ruff).
- Bootstrap: `just init` (runs `poetry install` and `pnpm install` for docs).

## Coding Style & Naming Conventions

- TypeScript: follow `style-guide.md`.
  - `camelCase` vars/functions, `PascalCase` types/classes, `kebab-case` file names.
  - Avoid `any` and `as` casts; validate unknown data with Zod.
  - ESLint forbids parent `../` imports; prefer aliases or local `./`.
- Python: PEP 8 via Ruff; `snake_case` for functions/vars, `PascalCase` classes.
- Formatting: Prettier (TS) and Ruff formatter (Py). Commit formatted code.

## Testing Guidelines

- Frontend E2E: Playwright specs in `playwright-test/*.spec.ts`.
  - Example: `npx playwright test --project=chromium`.
- Python: Pytest with pattern `*_test_.py` (see `pytest.ini`).
  - Example: `poetry run pytest blocks/SCIPY/SIGNAL -k WELCH`.
- Coverage: TS via Istanbul/nyc; keep changes from reducing coverage.

## Commit & Pull Request Guidelines

- Commits: short, imperative subject, reference scope when helpful.
  - Example: `captain: increase ky request timeout`.
- PRs: include what/why, testing steps, and screenshots for UI changes.
- Link related issues (`Fixes #123`) and note breaking changes.
- Ensure `pnpm lint && pnpm build && poetry run pytest` pass before requesting review.

## Security & Configuration Tips

- Backend reload in dev: set `DEPLOY_STATUS=dev` (see `main.py`).
- Secrets: use environment variables; never commit credentials.
- Node: use `pnpm` (see `packageManager`), Python: `poetry` with Python 3.11.

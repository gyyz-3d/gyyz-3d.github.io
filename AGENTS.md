# Repository Guidelines

## Project Structure & Module Organization

- `frontend/app/` contains Next.js routes and styles. Keep the Chinese tour at `/tour/` and its English counterpart at `/en/tour/` in sync.
- `frontend/src/ui/` contains React components. In `frontend/src/scenes/`, edit `guiyang-campus.ts` for landmarks and camera poses, and `campus-navigation.ts` for nearby destinations.
- `3d-render/` generates the models in `frontend/public/campus-preview/`. Consult [the generator guide](3d-render/README.md) to locate a building and [the asset map](docs/assets.md) to identify its detail file. Five navigation areas share four detail files.

## Build, Test, and Development Commands

Run commands from the repository root. Start with `pixi install --locked`, then `pixi run setup` to install frontend dependencies from the Bun lockfile.

| Command | Purpose |
| --- | --- |
| `pixi run dev` | Start the local development server. |
| `pixi run check` | Run strict TypeScript checks, ESLint, and Bun unit tests. |
| `pixi run build` | Export the static site to `frontend/out/`. |
| `pixi run browser` | Install Chromium before running E2E tests or generating the poster. |
| `pixi run e2e` | Build and exercise the export with Playwright. |
| `pixi run verify-assets` | Compare the latest export with the six tracked campus assets. |

After geometry changes, run `pixi run render`. Refresh the poster with `pixi run poster` if the overview changes. Commit updated assets alongside their generator changes.

## Coding Style & Naming Conventions

Use two spaces, double quotes, and semicolons in TypeScript. Use PascalCase for components, camelCase for functions, and kebab-case for files such as `site-header.tsx`. Use four spaces and snake_case in Python. Follow [the frontend instructions](frontend/AGENTS.md) before editing Next.js code.

## Testing Guidelines

Place Bun tests in `frontend/tests/*.test.js` and run them with `pixi run test`. Cover changed routes, camera transitions, and asset budgets. Extend `frontend/tests/e2e.mjs` for user interactions. Verify that home pages request no models and that detail downloads start only after landmark selection.

## Commits & Pull Requests

Use short imperative subjects such as `Fix camera framing at Nanming Gate`. Describe the change, link relevant issues, and list checks run. For visual changes, include desktop and mobile screenshots from matching viewpoints.

CI checks pushes and pull requests targeting `dev` and `main`. Only successful pushes or manual runs on `main` deploy to GitHub Pages.

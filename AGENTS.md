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

## Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) for authored commits and squash merges. Write the subject in English as `type(scope): description`.

- Choose one lowercase type from `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore` or `revert`.
- Use a short lowercase scope such as `tour`, `viewer`, `models`, `e2e`, `actions` or `pages`. Omit the scope for repository-wide changes.
- Start the description with an imperative verb. Keep the full subject within 72 characters and omit the trailing period.
- Keep each commit focused. When context matters, add a blank line and explain the reason and impact in the body. Mark breaking changes with `!` before the colon and include a `BREAKING CHANGE:` footer with migration instructions.

Examples include `fix(viewer): correct camera framing at Nanming Gate`, `perf(models): reduce the overview mesh size` and `docs: update local setup instructions`.

## Issues & Pull Requests

Use the [issue forms](.github/ISSUE_TEMPLATE/) for bugs, model corrections and feature requests. Reports may be in Chinese or English. For campus corrections, identify the viewpoint and distinguish observations from estimates.

Write PR titles and bodies in English. Apply the commit subject rules above to the title so it can serve as the squash commit subject. Describe the full branch change relative to the target branch.

Follow the [PR template](.github/pull_request_template.md) when creating or updating a PR, including through the CLI or API. Remove instructional comments before submission.

- **Summary** explains the problem, solution and impact. Flag breaking changes and migration steps when relevant.
- **Verification** lists checks actually run, results and any testing gaps.
- **Screenshots** pairs desktop and mobile screenshots from matching viewpoints for visual changes. Omit this section for nonvisual changes.
- **Related issues** uses `Closes #123` only for resolved issues, `Refs #123` for related work or `None` when no issue applies.

CI checks pushes to `main` and pull requests targeting `main`. Only successful pushes or manual runs on `main` deploy to GitHub Pages. Respect branch protection and verified signature requirements on `main`.

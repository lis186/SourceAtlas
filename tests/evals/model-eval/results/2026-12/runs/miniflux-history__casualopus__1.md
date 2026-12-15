The history shows a Go codebase (Miniflux, a feed reader) that started as a one-person project in November 2017. It is still led by that person, but it is now much more active and has a second regular maintainer.

## Timeline and pace
- **3,057 commits**, from "First commit" by Frédéric Guillot on 2017-11-19 to the latest on 2026-09-16, about three months before today. There are 108 tags; the newest release is **v2.3.3** (2026-07-22).
- **v2.0.0 was tagged in January 2018**, only two months after the first commit. This repo appears to be the Miniflux 2 rewrite, not the original project.
- Commits per year: 114 (2017), 326 (2018), then about 120–210 a year from 2019 to 2022. After that it rises: **314 (2023), 509 (2024), 657 (2025)** and 419 so far in 2026. The project is speeding up, not winding down.
- Minor releases are far apart: 2.1.0 in Feb 2024, 2.2.0 in Aug 2024, 2.3.0 in May 2026. Most releases in between are patch versions.

## Who works on it
- **Frédéric Guillot** has the most commits (680 non-merge) and has been the top committer every single year.
- **jvoisin / Julien Voisin** (about 440 commits combined) is effectively the second maintainer. He went from occasional commits to 100+ a year from 2024 on, which matches the jump in activity.
- **dependabot** has made 380 commits. Dependency bumps (`build(deps)`) are the most common single commit category.
- Apart from them, contributions come from many people in small amounts, mostly translations and integrations.

## What the work is about
Commit types since the project adopted Conventional Commits (last ~2,000 commits):

| Type | Count | Notes |
|---|---|---|
| refactor | 285 | mostly sanitizer, JS, storage, processor |
| feat | 274 | 62 are locale/translation updates |
| fix | 253 | UI, storage, API, Google Reader API |
| build | 238 | almost all dependency bumps |
| perf | 108 | sanitizer and storage queries |
| test | 36 | |

The recent work leans towards refactoring and performance (about 390 commits) more than new features. That fits a mature project being tightened up rather than expanded.

## Areas that change most often
1. `internal/locale` and `locale/translations`: i18n changes constantly.
2. `internal/ui` and `internal/template`: the web front end.
3. `internal/reader`: feed fetching, parsing and the HTML sanitizer. This is the core, and it is where most refactor and perf commits land.
4. `internal/storage`, `internal/integration`, `internal/api`, `internal/googlereader`: persistence, third-party integrations and the two client APIs.

## Recent focus
Among the latest commits are security fixes on authentication: enforcing `DISABLE_LOCAL_AUTH` on the API and on password changes, and rejecting Google Reader tokens when no password is set. Together with all the sanitizer work, this suggests the maintainers are currently putting effort into security.

**In short:** this is a stable, long-lived self-hosted app built around one main author. Since 2024 a second maintainer and heavy automation have roughly tripled the commit rate. Most of that work goes into feed parsing and sanitization, the UI, translations and keeping dependencies up to date.
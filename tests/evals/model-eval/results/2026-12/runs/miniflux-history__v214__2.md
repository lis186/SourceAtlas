🗺️ **SourceAtlas: History**
───────────────────────────────
📜 miniflux │ 2025-09-21 → 2026-09-21 (12 months, anchored on the newest commit, 2026-09-21) │ **512 commits** (non-merge; 0 merge commits)

I used code-maat 1.0.4 (`revisions`, `coupling`, `entity-ownership`) on `git log --numstat` of HEAD. It covers 2,198 entities and 48 distinct author names.

## Hotspots
The raw top two are churn noise: `go.mod` (74) and `go.sum` (71), both from dependabot. Other noise: 24 locale commits (each locale file at 12–16 revs) and CI workflows (`docker.yml` 15, `debian_packages.yml` 14).

| # | File | Revs | Driver |
|---|---|---|---|
| 1 | `internal/reader/sanitizer/sanitizer.go` (641 LOC) | 34 | 15 refactor, 9 perf, 3 fix, 2 feat. +665/−637 lines of churn in a 641-line file. Security-critical HTML allowlist. |
| 2 | `internal/googlereader/handler.go` (1312 LOC) | 25 | 9 of the 25 commits landed in 2026-03 (Google Reader compat push) |
| 3 | `internal/database/migrations.go` | 20 | Schema migrations from 10 distinct authors |
| 4 | `internal/storage/entry_query_builder.go` | 16 | Query-builder refactors (INNER JOIN, consistent construction), 7 authors |
| 5 | `sanitizer_test.go` | 16 | Follows #1 |
| 6 | `internal/reader/subscription/finder.go` | 15 | Feed discovery (e.g. GitHub feeds) |
| 7 | `api/entry_handlers.go`, `storage/entry.go` | 14 each | Entry ID listing, starred PUT, language fields |
| 8 | `template/functions.go`, `miniflux.1`, `ui/ui.go` | 13 each | |

## Temporal Coupling
Unfiltered, the top ~100 pairs are all locale files at 100% degree (12 shared revs). That's expected, since every string change touches every locale. The table below excludes locales, `go.mod`, `go.sum` and `.github`, with a minimum of 4 shared revs.

| Pair | Degree | Revs | Type |
|---|---|---|---|
| `model/integration.go` ↔ `ui/integration_show.go` | 100% | 5 | Cross-layer |
| `storage/integration.go` ↔ `ui/form/integration.go` | 92% | 7 | Cross-layer |
| `integration/integration.go`, `model/integration.go`, `storage/integration.go`, `ui/form/integration.go`, `ui/integration_show.go` and `templates/views/integrations.html` (pairwise) | 76–90% | 6–7 | 6-file "add integration" change |
| `atom_03_adapter.go` ↔ `atom_10_adapter.go` | 85% | 7 | Parallel implementations |
| `config/options.go` ↔ `options_parsing_test.go` | 81% | 11 | Implementation ↔ test |
| `urllib/url.go` ↔ `url_test.go` | 94% | 10 | Implementation ↔ test |
| `http/response/builder.go` ↔ `builder_test.go` | 88% | 9 | Implementation ↔ test |

**Hidden dependency:** adding an integration means editing about 6 files across model, storage, form, UI, template and integration code, and nothing enforces that all of them get updated. `sanitizer.go` and `googlereader/handler.go` co-change only with their own tests in this window, with no cross-module coupling.

## Knowledge Map
I merged identities by name and email:
- "Frédéric Guillot" (2 emails) plus "Fred" (same noreply email): 210 commits.
- "jvoisin" plus "Julien Voisin": 122 commits.
- dependabot[bot]: 89 commits, a bot.

| Contributor | Commits | Share |
|---|---|---|
| Frédéric Guillot (maintainer) | 210 | 41% |
| jvoisin / Julien Voisin | 122 | 24% |
| dependabot[bot] | 89 | 17% |
| gudvinr | 24 | 5% |
| Mateusz Jabłoński | 7 | 1% |
| Bùi Minh Đức | 5 | 1% |
| ~42 others | ≤4 each | |

Humans account for 423 commits. Per area, by lines added from code-maat `entity-ownership`:
- **`sanitizer.go`:** Guillot 305 (+18 as Fred) and jvoisin 286 (+55 as Julien Voisin). Ownership is genuinely shared.
- **`googlereader/handler.go`:** Guillot 251, gudvinr 60, jvoisin 49. Guillot dominates.
- **`migrations.go`:** jvoisin 108, Guillot 90 (+18), plus 8 occasional contributors at about 7 lines each.
- **`subscription/finder.go`:** jvoisin 139 (+37), Mateusz Jabłoński 80.
- **`entry_query_builder.go`:** jvoisin 60, John Brayton 26, Guillot 22 (+14).

## Timeline
Commits per month:

| Month | Commits |
|---|---|
| 2025-09 | 11 |
| 2025-10 | 29 |
| 2025-11 | 22 |
| 2025-12 | 30 |
| 2026-01 | 56 |
| 2026-02 | 47 |
| **2026-03** | **97** |
| 2026-04 | 44 |
| **2026-05** | **80** |
| 2026-06 | 37 |
| 2026-07 | 38 |
| 2026-08 | 14 |
| 2026-09 (to the 21st) | 6 |

Activity peaks in March and May, then tapers sharply from August. One commit has a 2025-07 author date but falls in the window by commit date.

- **Releases:** v2.2.13 (2025-10-18), v2.2.14 (10-22), v2.2.15 (12-09), v2.2.16 (2026-01-06), v2.2.17 (02-13), v2.2.18 (03-14), v2.2.19 (04-04), **v2.3.0 (05-15)**, v2.3.1 (05-29), v2.3.2 (06-26), v2.3.3 (07-24, latest tag).
- **2026-02-06:** security fix to stop exposing the version on an unauthenticated endpoint.
- **2026-03-01/02:** SSRF protection for integration clients, then a fix for a TOCTOU/DNS-rebinding hole in the private-network check.
- **2026-03:** Google Reader handler rework (9 commits to `handler.go`), plus a storage/response/fetcher "make the builder actually build" refactor series.
- **2026-05-11:** `security(webauthn)!` now requires discoverable passkeys, a breaking change.
- **2026-05-15:** v2.3.0 parses and persists feed and entry language from RSS, Atom, JSON and RDF.
- **2026-05-17:** constant-time comparison for metrics credentials.
- **2026-06-02:** username lookups no longer leak existence via timing.
- **2026-09-11:** `DISABLE_LOCAL_AUTH` is now enforced on the API and password changes. A related fix (589659ff) makes Google Reader reject auth tokens when no password is set.

## Risks
1. **`sanitizer.go` is the riskiest file.** It's the top hotspot and security-critical. Its churn is roughly its own size in a year, and 15 of its commits are refactors. Effectively two people own it. Its test file does co-change (16 revs), so keep that discipline.
2. **`googlereader/handler.go`** has 1312 lines and 25 revs, with no `handler_test.go`. The package only has `item_test.go` and `middleware_test.go`. The recent auth fix shows auth bugs live here.
3. **Bus factor.** The top two humans account for 332 of 423 human commits (78%), and Guillot alone for 50%. Monthly commits fell from 97 in March to 6 in September. I can't tell from git alone whether that's a quiet period or reduced maintainer capacity.
4. **Security-fix cadence.** There are 7 commits with security-related keywords in their messages. Several are follow-ups: the SSRF fix was patched again the next day, and the `DISABLE_LOCAL_AUTH` gap was found in September 2026. Authorization checks look scattered rather than centralized.
5. **`migrations.go`** is a single append-only file with 10 authors in 20 revs, which invites merge conflicts and version collisions. Two migration-correctness fixes landed in the window (v127 orphaned entries, MD5 → SHA-256).
6. **The 6-file integration change** is easy to leave half-done.
7. **Noise.** 17% of commits are dependabot and 24 are locale updates.

## Recommendations
- Add handler-level tests for `googlereader/handler.go` before changing it further, especially around auth and token paths.
- Fuzz or table-test the sanitizer against known XSS corpora before more perf refactors.
- Consolidate auth checks (local-auth disabled, token validation) into shared middleware.
- Split `migrations.go` per version, or add a CI check for duplicate version numbers.
- Document or scaffold the "add integration" checklist.

Next: `/sourceatlas:impact "internal/reader/sanitizer/sanitizer.go"` · `/sourceatlas:flow "google reader authentication"`

💾 Saved to .sourceatlas/history.md
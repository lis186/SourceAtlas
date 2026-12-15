🗺️ SourceAtlas: History
───────────────────────────────
📜 **miniflux** │ 2025-09-21 → 2026-09-21 (12 months before newest commit) │ 512 non-merge commits, 48 authors, 2,198 files touched

Branch is `HEAD`, not `--all`. The newest commit is dated 2026-09-21, so I anchored the window there instead of today's date. I used code-maat 1.0.4 for the hotspot, coupling and ownership numbers. Coupling was run with `-n 4 -m 4 -i 3` for the non-locale view.

## Hotspots (revisions)

| Rank | File | Revs | Type |
|---|---|---|---|
| 1–2 | `go.mod` / `go.sum` | 74 / 71 | Churn (dependabot) |
| 3 | `internal/reader/sanitizer/sanitizer.go` | 34 | **Real hotspot** |
| 4 | `internal/googlereader/handler.go` | 25 | **Real hotspot** |
| 5 | `internal/database/migrations.go` | 20 | Real, append-only |
| 6 | `internal/storage/entry_query_builder.go` | 16 | **Real hotspot** |
| 8 | `internal/reader/sanitizer/sanitizer_test.go` | 16 | Test partner of #3 |
| 9 | `internal/reader/subscription/finder.go` | 15 | Real |
| 10–11 | `.github/workflows/docker.yml` / `debian_packages.yml` | 15 / 14 | CI churn |
| 13 | `internal/api/entry_handlers.go` | 14 | Real |
| 15 | `internal/storage/entry.go` | 14 | Real |

**Churn noise:**
- Locale files each have 12–16 revisions (`pl_PL` 16, `de_DE` 14, most others 13). They change in lockstep with each other.
- `miniflux.1` has 13 revisions, from option changes.
- Workflows and `go.mod`/`go.sum` are bot or CI driven.

**What drives the real hotspots:**
- **`sanitizer.go`:** a security-sensitive HTML sanitizer under steady hardening and refactoring. One example is the 2026-06-05 removal of the `maxDepth` limit. It has about 665 added and 636 deleted lines across the main authors, so it has been heavily rewritten.
- **`googlereader/handler.go`:** the Google Reader API compatibility layer. Recent commits include the auth-token fix.
- **`entry_query_builder.go` and `entry.go`:** entry filtering, search and tag predicates. Examples are the 2026-05-26 `WithTags` collapse and the 2026-06-12 swap to `websearch_to_tsquery`.
- **`migrations.go`:** each schema change appends to it. Two recent examples are the 2026-06-09 SHA-256 enclosure index and the 2026-07-13 fix to migration v127.

## Temporal Coupling

**Expected (parallel or impl↔test):**

| Pair | Degree | Revs |
|---|---|---|
| All locale file pairs (e.g. `it_IT` ↔ `ja_JP`) | 100% | 12 |
| `timezone.go` ↔ `timezone_test.go` | 100% | 4 |
| `readingtime.go` ↔ `readingtime_test.go` | 100% | 4 |
| `urllib/url.go` ↔ `url_test.go` | 94% | 10 |
| `config/options.go` ↔ `options_parsing_test.go` | 81% | 11 |
| `atom_03_adapter.go` ↔ `atom_10_adapter.go` | 85% | 7 |

**Cross-layer (hidden dependencies):** the integrations cluster. Adding or changing an integration touches all of these files together.

| Pair | Degree | Revs |
|---|---|---|
| `model/integration.go` ↔ `ui/integration_show.go` | 100% | 5 |
| `storage/integration.go` ↔ `ui/form/integration.go` | 92% | 7 |
| `integration/integration.go` ↔ `model/integration.go` | 90% | 6 |
| `model/integration.go` ↔ `templates/views/integrations.html` | 90% | 6 |
| `integration/integration.go` ↔ `storage/integration.go` | 76% | 7 |

The cluster spans five layers: model, storage, form, UI handler and template, plus the dispatcher in `internal/integration`.

## Knowledge Map

I merged identities by name variants: `Frédéric Guillot` (two emails) and `Fred` are one person, and so are `jvoisin` and `Julien Voisin`.

| Contributor | Commits | Notes |
|---|---|---|
| Frédéric Guillot (+ `Fred`) | 210 (184 + 26) | Maintainer, about 41% of commits |
| jvoisin | 107 | Plus 15 under the `Julien Voisin` identity, about 122 total |
| dependabot[bot] | 89 | Bot |
| gudvinr | 24 | Strong in API and Google Reader |
| Mateusz Jabłoński | 7 | Strong in the subscription finder |

**Per area (lines added):**
- **`sanitizer.go`:** Guillot 305+18, jvoisin 286 and Julien Voisin 55. Two people hold the knowledge.
- **`googlereader/handler.go`:** Guillot 251, gudvinr 60, jvoisin 49. Guillot is dominant.
- **`subscription/finder.go`:** jvoisin 139, Jabłoński 80, Julien Voisin 37. Guillot is almost absent here (15 lines).
- **`entry_query_builder.go`:** 7 authors, none dominant.
- **`migrations.go`:** 10 authors. jvoisin added 108 lines and Guillot 90 (+18 as Fred). Every other author added 8 or fewer.

Humans total 459 of the 512 commits once bots are excluded. The long tail is wide: 48 authors in all, most with 1–5 commits.

## Timeline

Monthly commit volume peaked in March 2026: 92 commits, against 12 in Sept 2025 and 6 in Sept 2026. The count for the last month is partial.

- **2026-01-06:** v2.2.16
- **2026-02-13:** v2.2.17
- **2026-03-14:** v2.2.18
- **2026-04-04:** v2.2.19
- **2026-05-15:** **v2.3.0** (minor release)
- **2026-05-29:** v2.3.1
- **2026-06-11 to 06-19:** entry ID listing endpoint, and API `starred` set via `PUT /v1/entries`
- **2026-06-12:** refactors to the response builder, request builder and atom adapters, plus `websearch_to_tsquery`
- **2026-06-26:** v2.3.2
- **2026-07-01 to 07-02:** feed and entry language support (parse, persist, `lang` attribute, client structs)
- **2026-07-16:** TLS certificate reload on SIGHUP, GitHub feed discovery
- **2026-07-24:** v2.3.3 (the latest tag)
- **2026-08-22:** dropped the redundant `entries_user_status_changed_idx`
- **Latest commits:** DISABLE_LOCAL_AUTH enforcement on the API and password changes, and a Google Reader auth-token fix

The newest commit is about two months after v2.3.3, so there are unreleased security-related fixes.

## Risks

1. **Security-sensitive hotspot.** `sanitizer.go` has 34 revisions and heavy rewriting by two main authors. A regression could cause an XSS hole. It does have a test file, which changed 16 times.
2. **Google Reader handler has no handler test.** The package has `item_test.go` and `middleware_test.go`, but no `handler_test.go`. The 25-revision file carries recent auth fixes and is mostly Guillot's code (251 added lines), which makes it a bus-factor risk.
3. **Maintainer concentration.** Guillot accounts for about 41% of commits, and `migrations.go`, `handler.go` and `sanitizer.go` rely on him or on jvoisin.
4. **Integrations coupling.** Adding an integration means editing five or more files in different layers, with 76–100% co-change. Missing one gives a runtime or UI inconsistency that the compiler may not catch.
5. **Migrations hotspot.** It has 20 revisions, and two touched migration correctness: the v127 orphan-entries fix and the MD5-to-SHA-256 index change. Edits to migrations that have already shipped are risky.
6. **Locale lockstep.** Every translation file changes together, at 100% coupling. A missed locale is easy, so verify that a check enforces it.

## Recommendations

- Add `handler_test.go` coverage for the Google Reader auth paths before the next release.
- Pair-review any change to `sanitizer.go` and keep adding regression tests for it.
- Consider an integration-registration pattern, or a checklist or test, that spans the five layers.
- Cut a release soon to ship the unreleased auth fixes.
- Spread ownership of `migrations.go` and the Google Reader handler by having a second maintainer review them.

**Suggested next:** `/atlas.impact "internal/reader/sanitizer/sanitizer.go"` · `/atlas.flow "Google Reader authentication"`

I didn't write `.sourceatlas/history.md`, because `--save` wasn't passed.
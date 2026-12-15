🗺️ **SourceAtlas: History**
───────────────────────────────
📜 miniflux │ 2025-09-21 → 2026-09-21 │ 512 commits

The window is anchored on the newest commit (4e6d7f93, 2026-09-21) on branch `HEAD`. It covers 512 non-merge commits (0 merges), 48 author names and 2,198 files touched. I used code-maat 1.0.4 (revisions, coupling, authors) plus `git log`.

## Hotspots (commits in window)
**Churn noise, excluded from the table:**
- `go.mod` (74 commits) and `go.sum` (71), mostly dependabot, which made 89 commits in all.
- 30+ `internal/locale/translations/*.json` files, at about 13–16 commits each.
- `.github/workflows/*`, at 14–15 each.
- `miniflux.1`, 13 commits (the man page, which follows config options).

| File | Revs | Main authors | What drives it |
|---|---|---|---|
| `internal/reader/sanitizer/sanitizer.go` | 34 | jvoisin 22, Guillot 11 | HTML sanitising and security hardening, plus refactors (iterator, StripTags, maxDepth removal). `sanitizer_test.go` has 16 revs. |
| `internal/googlereader/handler.go` | 25 | Guillot 14, jvoisin 5, gudvinr 4 | Google Reader API compatibility and auth fixes. No `handler_test.go` (only item and middleware tests). |
| `internal/database/migrations.go` | 20 | jvoisin 8, Guillot 6 | Schema and index changes (redundant indexes dropped 2026-05-16 and 2026-08-22). No test file in `internal/database`. |
| `internal/storage/entry_query_builder.go` | 16 | jvoisin 5, Guillot 5, gudvinr 3 | Query-builder refactor in May 2026 and a SQL-injection fix on 2026-05-16. No dedicated test file. |
| `internal/reader/subscription/finder.go` | 15 | jvoisin 8, Jabłoński 3 | Feed discovery (GitHub feeds added 2026-07-16). `finder_test.go` exists. |
| `internal/api/entry_handlers.go` | 14 | Guillot 7, gudvinr 4 | API entry endpoints. `api_test.go` and `api_integration_test.go` exist. |
| `internal/storage/entry.go` | 14 | not checked | Entry persistence. |
| `internal/template/functions.go`, `internal/ui/ui.go` | 13 each | not checked | Template functions and route registration. |
| `internal/config/options.go` | 12 | not checked | New options. Co-changes with `options_parsing_test.go` (81%) and `miniflux.1`. |

## Temporal Coupling (code-maat degree %)
| Pair | Degree | Avg revs | Type |
|---|---|---|---|
| `model/integration.go` ↔ `ui/integration_show.go` | 100 | 5 | **Hidden cross-layer cluster.** |
| `storage/integration.go` ↔ `ui/form/integration.go` | 92 | 7 | Same cluster. |
| `model/integration.go` ↔ `templates/views/integrations.html` | 90 | 6 | Same cluster. |
| `integration/integration.go` ↔ `model/integration.go` | 90 | 6 | Same cluster. |
| `urllib/url.go` ↔ `url_test.go` | 94 | 10 | Implementation and test (expected). |
| `rewrite/content_rewrite_functions.go` ↔ `content_rewrite_test.go` | 92 | 7 | Implementation and test. |
| `fetcher/request_builder.go` ↔ its `_test.go` | 90 | 6 | Implementation and test. |
| `response/builder.go` ↔ its `_test.go` | 88 | 9 | Implementation and test. |
| `config/options.go` ↔ `options_parsing_test.go` | 81 | 11 | Implementation and test. |
| `atom_03_adapter.go` ↔ `atom_10_adapter.go` | 85 | 7 | Parallel implementations (expected). |
| `json/adapter.go` ↔ `rss/adapter.go` | 66 | 11 | Parallel feed adapters. `atom_03_adapter.go` ↔ `rss/adapter.go` is also at 66%. |
| Workflows `build_binaries`, `rpm_packages`, `debian_packages` | 64–76 | 11–13 | CI packaging moves together. |

The integration cluster is the hidden dependency. Adding or changing an integration touches the model, storage, UI form, UI handler, template and integration dispatcher together.

## Knowledge Map
I merged identities by hand, using the same noreply id and name variants.
- **Frédéric Guillot** (maintainer): 119 + 65 + 26 (as "Fred") = **210** commits, 41%.
- **jvoisin / Julien Voisin**: 107 + 15 = **122** commits, 24%. They dominate the sanitizer, finder and migrations history.
- **dependabot[bot]**: 89 commits, 17%. This is a bot, not a knowledge holder.
- **Other contributors**: gudvinr 24, Mateusz Jabłoński 7, Bùi Minh Đức 5, Matthaiks 4, Bram Duvigneau 4, then a long tail of one-to-three-commit contributors.
- Guillot and jvoisin together account for about 65% of all commits.

## Timeline
- **Releases:** 2.2.14 (2025-10-22), 2.2.15 (12-09), 2.2.16 (2026-01-06), 2.2.17 (02-13), 2.2.18 (03-14), 2.2.19 (04-04), **2.3.0 (05-15)**, 2.3.1 (05-29), 2.3.2 (06-26), 2.3.3 (07-24).
- **2026-03-01/02:** SSRF protection for integration HTTP clients, then a fix for an SSRF TOCTOU/DNS-rebinding hole in the private-network check.
- **2026-05-08/09:** POST now required for `/logout`, feed refresh and OAuth2 unlink.
- **2026-05-16:** SQL-injection fix in storage.
- **May–June 2026:** a large refactor wave across storage query builders, the sanitizer and the response/fetcher builders.
- **2026-07-01/02:** feed and entry language parsing across RSS, Atom, RDF and JSON Feed, with `lang` in the UI.
- **2026-07-16:** TLS certificate reload on SIGHUP.
- **Most recent commits:** auth fixes (`DISABLE_LOCAL_AUTH`, Google Reader tokens).
- **Commits per month:** 12 (2025-09), 29, 21, 30, 56, 48, **92 (2026-03)**, 47, 69, 43, 43, 16, 6 (2026-09). Activity has slowed since summer.
- **Commit types:** fix 128, refactor 112, build 90, feat 79, perf 58, test 12, ci 12, docs 8.

## Risks
1. **The sanitizer is the top code hotspot and it is security-critical.** It has 34 revisions, mostly from one person, and heavy refactoring on an XSS boundary. Its tests need to stay a gate.
2. **The Google Reader handler has 25 revisions and no handler-level test.** Recent changes there are auth fixes.
3. **`migrations.go` and `entry_query_builder.go` have no dedicated tests,** and a SQL-injection fix landed in this window.
4. **The bus factor is about 2.** Guillot and jvoisin hold about 65% of commits, and jvoisin holds most of the sanitizer, finder and migrations history.
5. **The integration cluster is a coupling trap.** Six files co-change at 76–100%, so it is easy to miss one.
6. **Dependency churn is constant.** There were 145 `go.mod`/`go.sum` changes, mostly automated.

## Recommendations
- Add tests for the `googlereader/handler.go` auth paths and the storage query builder before more refactors.
- Script or document an "add an integration" checklist.
- Widen sanitizer review beyond two people, and require tests with each sanitizer change.
- Filter locale, `go.mod` and `go.sum` paths out of future hotspot reports.

**Suggested next:** `/sourceatlas:impact "internal/reader/sanitizer/sanitizer.go"` · `/sourceatlas:flow "google reader auth"`

**Caveats:** identity merging and noise classification were done by hand. The "no test file" claims come from `ls` of the directories, not coverage data. I didn't check authors for `storage/entry.go`, `template/functions.go`, `ui/ui.go` or `config/options.go`.

💾 Saved to .sourceatlas/history.md
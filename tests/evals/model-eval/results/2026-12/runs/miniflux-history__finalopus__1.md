```
🗺️ SourceAtlas: History
───────────────────────────────
📜 miniflux │ 2025-09-21 → 2026-09-21 (12 months before HEAD's newest commit, branch HEAD) │ 512 commits (no merges)
```
There was no cache, so this is a fresh analysis. code-maat 1.0.4 was already installed and computed the revisions, coupling and ownership numbers. I used `git log` for authors, tags and commit types.

## 🔥 Hotspots

| # | File | Commits | Type | What drives it |
|---|------|--------:|------|----------------|
| – | `go.mod` / `go.sum` | 74 / 71 | **noise** | Dependabot bumps (89 bot commits) |
| 1 | `internal/reader/sanitizer/sanitizer.go` | 34 | **real** | 16 refactor, 10 perf, 5 fix. The May 2026 TruncateHTML speed-up, the stripIter rewrite and the maxDepth removal. Mostly Julien Voisin (22 commits). |
| 2 | `internal/googlereader/handler.go` (1,312 LOC) | 25 | **real** | 15 refactor, 7 fix. Changes come from outside the package: removing gorilla/mux, the http/response move and the storage query-builder rewrite. Recent fixes cover read/starred toggling, the item ID limit, a no-category panic, and rejecting auth tokens when no password is set. |
| 3 | `internal/database/migrations.go` (1,582 LOC) | 20 | **real** | Every schema change: integrations, the language column, index pruning, sessions. 10 different authors, the most of any file. |
| 4 | `internal/storage/entry_query_builder.go` | 16 | real | The May 23–26 builder refactor and the change to `websearch_to_tsquery` |
| 5 | `internal/reader/sanitizer/sanitizer_test.go` | 16 | real (test) | Moves with sanitizer.go |
| 6 | `internal/reader/subscription/finder.go` | 15 | real | Perf work plus GitHub feed discovery |
| 7 | `internal/api/entry_handlers.go` | 14 | real | New entry ID listing endpoint, starred via PUT, refactors |
| 8 | `internal/storage/entry.go` | 14 | real | Fix for deleted entries reappearing, perf |
| 9 | `internal/template/functions.go` / `internal/ui/ui.go` | 13 / 13 | real | Static asset cache busting, routing on ServeMux |
| – | `locale/translations/*.json` (×22) | 12–16 each | **noise** | Every new UI string touches all locales |
| – | `.github/workflows/*`, `miniflux.1` | 13–15 | **noise**-ish | CI action bumps; the man page follows new config options |

## 🔗 Temporal Coupling (code-maat, locales and go.mod filtered out)

| Pair | Degree | Avg revs | Verdict |
|------|-------:|---------:|---------|
| `model/integration.go` ↔ `ui/integration_show.go` | 100% | 5 | ⚠️ Cross-layer |
| `storage/integration.go` ↔ `ui/form/integration.go` | 92% | 7 | ⚠️ Cross-layer |
| `integration/integration.go` ↔ `model` / `ui` / `integrations.html` | 83–90% | 6 | ⚠️ Cross-layer |
| `database/migrations.go` ↔ the integration cluster | 34–41% | 11–12 | ⚠️ Cross-layer |
| `config/options.go` ↔ `miniflux.1` | 54% | 11 | ⚠️ Hidden: docs must be updated by hand |
| `client/client.go` ↔ `internal/api/api.go` / `api_integration_test.go` | 42–50% | 7–8 | ⚠️ Hidden: the public Go client must track the API |
| `api/entry_handlers.go` ↔ `ui/entry_search.go`, `ui/search.go` | 35–37% | 8–9 | ⚠️ Hidden: search logic exists in both API and UI |
| `http/response/builder.go` ↔ `ui/proxy.go` | 37–42% | 7–8 | ⚠️ Hidden |
| `storage/entry_query_builder.go` ↔ 5 `ui/*_entries.go` handlers | 31% | 10 | ⚠️ The builder's API leaks into every list handler |
| `ui/{category,feed,history,unread,tag_entries_all}_entries.go` ↔ each other | 100% | 3 | Parallel copy-paste handlers |
| `atom_03_adapter` ↔ `atom_10_adapter` ↔ `rss/adapter` ↔ `json/adapter` | 55–85% | 7–11 | Expected: parallel parsers |
| `urllib/url.go` ↔ test, `rewrite` ↔ test, `request_builder` ↔ test | 90–94% | 6–10 | ✅ Healthy: code changes with its tests |
| `sanitizer.go` ↔ `sanitizer_test.go` | 48% | 25 | 🟡 Lower than its neighbours, so about half of the sanitizer's changes come without test changes |

**Adding one integration touches 7 files across 5 layers:** model, storage, form, ui, template, integration and migrations, plus all 22 locale files.

## 👥 Knowledge Map

I merged identities: "Frédéric Guillot" and "Fred" across 2 emails are one person, "jvoisin" and "Julien Voisin" are one, and "Saleh" and "Salih Muhammed" share an email.

| Contributor | Commits | Share of 423 human commits |
|---|--:|--:|
| Frédéric Guillot (maintainer) | 210 | 50% |
| Julien Voisin (jvoisin) | 122 | 29% |
| gudvinr | 24 | 6% |
| Mateusz Jabłoński | 7 | — |
| 40 others (mostly locales, 1–5 commits each) | ~60 | — |
| 🤖 dependabot[bot] | 89 | (bot, excluded) |

47 distinct emails in total.

| Area | Commits | Top owners |
|---|--:|---|
| `internal/reader` (parsers, sanitizer) | 139 | **Julien Voisin 58**, Frédéric Guillot 48, gudvinr 12 |
| `internal/ui` | 93 | **Frédéric Guillot 54**, Julien Voisin 18 |
| `internal/storage` | 63 | Frédéric Guillot 24, Julien Voisin 20 |
| `internal/api` | 39 | **Frédéric Guillot 27**, gudvinr 5 |
| `internal/http` | 38 | Frédéric Guillot 23, Julien Voisin 10 |
| `internal/googlereader` | 33 | **Frédéric Guillot 20**, Julien Voisin 6 |
| `internal/database` | 20 | Julien Voisin 8, Frédéric Guillot 6 |
| `internal/locale` | 29 | Frédéric Guillot 13, then community translators |

These files had one author for ≥80% of ≥6 commits, all Frédéric Guillot:
- `ui/webauthn.go` (10/12)
- `ui/ui.go` (11/13)
- `ui/oauth2_callback.go` (7/8)
- `ui/middleware.go` (7/8)
- `api/user_handlers.go` (7/7)
- `googlereader/middleware.go` (6/7)
- `config/options_parsing_test.go` (10/12)

## 📅 Timeline

Commits per month: Sep 12 · Oct 29 · Nov 21 · Dec 30 · **Jan 56** · Feb 48 · **Mar 92** · Apr 47 · **May 69** · Jun 43 · Jul 43 · Aug 16 · Sep 6.

| Date | Event |
|---|---|
| 2025-09-30 | hstore dependency removed from the database |
| 2025-10-18 | **v2.2.14**. Go client gets `http.Client` and context support (1,864 lines) |
| 2025-12-09 / 2026-01-05 | v2.2.15 / v2.2.16. Google Reader CORS handler removed (breaking `!`), tokens no longer logged |
| 2026-02-12 | v2.2.17. Go 1.26; `ignore_entry_updates` feed option |
| 2026-03-14 | v2.2.18 |
| 2026-03-15 → 03-20 | **Largest refactor: gorilla/mux removed** across api, fever, googlereader and mediaproxy; response helpers moved (3,218 lines) |
| 2026-03-24 → 03-27 | OAuth2 rework: Google v2 endpoints, Google and OIDC made mutually exclusive |
| 2026-04-03 | v2.2.19 |
| 2026-04-11 | **Web sessions rewritten** (3,202 lines); cross-origin protection middleware added |
| 2026-04-17 → 05-11 | Auth hardening: logout/refresh/unlink require POST, discoverable passkeys required (breaking `!`), OAuth state checks |
| 2026-05-13 | **v2.3.0** |
| 2026-05-23 → 05-26 | Storage query-builder refactor; sanitizer TruncateHTML speed-up |
| 2026-05-28 / 06-25 | v2.3.1 / v2.3.2. Entry ID listing API, `websearch_to_tsquery` |
| 2026-07-01 → 07-02 | Feed and entry language support across RSS, Atom, RDF, JSON Feed, the UI and the client |
| 2026-07-22 | **v2.3.3**, the last tag in the window |
| 2026-08 → 09 | Activity slows (16, then 6 commits): DB index tuning, then auth fixes (`DISABLE_LOCAL_AUTH` enforced on the API, googlereader token rejection) |

## ⚠️ Risks

1. **Bus factor ≈ 2.** Two people wrote 79% of human commits. The auth surface (webauthn, oauth2, middleware, user API) and all of `internal/ui` are effectively one person, Frédéric Guillot.
2. **`googlereader/handler.go` is a fragile hotspot.** It is 1,312 LOC and changed 25 times, but its tests only cover `item` and `middleware`, not the handler. Several fixes in the window were behaviour bugs: read/starred toggling, the ID limit, a panic, and an auth bypass. It also breaks whenever storage or http refactors happen elsewhere.
3. **`migrations.go` has no tests in its package.** It is 1,582 LOC with 10 authors and changes in step with each integration. One migration fix landed after release (v127 orphaned entries, 2026-07-13).
4. **`internal/ui` has 104 Go files and only 3 test files**, yet it holds the most security-sensitive code that churned this year.
5. **Shotgun surgery for integrations.** Each new integration means 7 code files plus 22 locales and a migration.
6. **Hidden sync points that review can easily miss:** the `miniflux.1` man page vs `config/options.go`, `client/` vs `internal/api`, and API search vs UI search.
7. **The sanitizer is an XSS boundary under heavy perf refactoring** (10 perf and 16 refactor commits), and only 48% of those changes came with test changes.

## ✅ Recommendations

- Add handler-level tests for `googlereader/handler.go`, covering edit-tag, stream IDs and auth, before the next storage refactor.
- Add a migration smoke test, applying every version to a fresh Postgres and to a fixture DB.
- Require sanitizer changes to come with test changes, and consider fuzzing `sanitizer.go`.
- Pull the shared logic out of the 5 `ui/*_entries.go` handlers, and share one search implementation between API and UI.
- Build a CI check (or `go generate`) that keeps `miniflux.1` in sync with `config/options.go`, and one that checks `client/` against API changes.
- Spread review knowledge of `ui/webauthn.go`, `oauth2_callback.go` and `api/user_handlers.go` to a second maintainer.

**Suggested next commands:**
- `/atlas.impact "internal/googlereader/handler.go"`
- `/atlas.flow "add a new third-party integration"`
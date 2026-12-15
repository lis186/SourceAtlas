🗺️ **SourceAtlas: History** — miniflux, last 12 months (2025-12-15 to 2026-12-15)

I analyzed 432 commits touching 470 files, using code-maat 1.0.4. The full report is in `.sourceatlas/history.md`.

**Hotspots** (complexity = LOC × revisions)

| File | Revisions | LOC | Score |
|---|---|---|---|
| `internal/googlereader/handler.go` | 24 | 1312 | 31,488 |
| `internal/config/options_parsing_test.go` | 12 | 2090 | 25,080 |
| `internal/database/migrations.go` | 14 | 1582 | 22,148 |
| `internal/reader/sanitizer/sanitizer.go` | 28 | 641 | 17,948 |
| `internal/reader/sanitizer/sanitizer_test.go` | 14 | 1076 | 15,064 |

- `go.mod` (52 revisions) and `go.sum` (49) top the raw revision count. That churn comes from dependabot, which made 61 commits, so I treated it as normal.
- `migrations.go` is an append-only list, so its growth is expected.

**Temporal coupling**
- Most pairs are expected. All 231 pairs between locale JSON files score 1.0, which is by design. Test and production file pairs are also tightly coupled: `urllib/url.go` at 0.94, `request_builder.go` at 0.90, and `config/options.go` at 0.85.
- The one worth a look is `atom_03_adapter.go` and `atom_10_adapter.go` at 0.85 (7 co-changes). That looks like duplicated logic.
- I found no suspicious cross-layer coupling.

**Knowledge distribution**
- Most areas have 2–3 active contributors: `internal/reader`, `internal/storage` and `internal/database`.
- `internal/ui` is dominated by one person, Frédéric Guillot, with 47 of about 68 recent commits. `internal/api` is similar, with 25 of about 34.
- In the last 6 months, the areas with the most single-contributor files were `internal/template/templates/views` (13 files) and `internal/ui` (10 files).
- Author names look duplicated: "Frédéric Guillot" and "Fred" are probably the same person, as are "jvoisin" and "Julien Voisin". Per-person counts are therefore approximate.

**Priority actions**
1. Split `internal/googlereader/handler.go` by endpoint group, for example stream, subscription and tag handlers.
2. Make sure `sanitizer_test.go` covers each change to `sanitizer.go`. It is security-sensitive and changed 28 times.
3. Extract the shared logic between the two Atom adapters.
4. Spread review and ownership of `internal/ui` beyond one contributor.

💾 Saved to `.sourceatlas/history.md`

I checked that every file named in the hotspot list and coupling pairs exists. I spot-checked the `handler.go` count against `git log` (24, which matches). I did not spot-check the other revision counts or run the contributor-name check against `git shortlog`.

**Recommended next**
1. `/sourceatlas:impact "internal/googlereader/handler.go"`
2. `/sourceatlas:pattern "feed format adapter"`
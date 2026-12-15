🗺️ **SourceAtlas: History** — miniflux, 12 months. I analyzed 432 commits with code-maat. The log has no commits after 2026-09-12, so the last three months of the window are empty.

**Hotspots**
- I left out `go.mod` (52 revisions) and `go.sum` (49). That churn is dependabot, which made 61 of the commits.
- Complexity here is lines of code × revisions. The first four files are over the 10,000 threshold for a refactoring candidate.

| File | Revisions | LOC | Complexity |
|---|---|---|---|
| `internal/googlereader/handler.go` | 24 | 1312 | 31,488 |
| `internal/database/migrations.go` | 14 | 1582 | 22,148 |
| `internal/reader/sanitizer/sanitizer.go` | 28 | 641 | 17,948 |
| `internal/reader/sanitizer/sanitizer_test.go` | 14 | 1076 | 15,064 |
| `internal/storage/entry.go` | 14 | 707 | 9,898 |

- `sanitizer.go` is the most-changed source file.

**Temporal coupling** (degree ≥ 50%)
- Most pairs are expected:
  - Test and production files: `urllib/url.go` with `url_test.go` (94%), and `config/options.go` with `options_parsing_test.go` (85%).
  - All the locale JSON files, which change together at 100%.
  - The CI workflow files.
  - `options_parsing_test.go` with `miniflux.1` (60%).
- The one pattern worth a look is the feed adapters. `atom_03_adapter.go` and `atom_10_adapter.go` are coupled at 85%, and both are coupled with `rss/adapter.go` (66% and 58%). `json/adapter.go` is coupled with `rss/adapter.go` at 70%. Shared helpers could be extracted.
- I found no suspicious cross-layer coupling.

**Knowledge**
- `internal/reader/` is shared between jvoisin (44 commits) and Frédéric Guillot (34), with gudvinr at 12.
- `internal/api/` and `internal/ui/` rely mostly on one contributor, Frédéric Guillot (25 and 47 commits). I rate that a medium bus-factor risk.
- About 116 files had a single contributor in the last 6 months, mostly translations.
- Some names are probably the same person, which skews the stats: "Fred" and "Frédéric Guillot", and "jvoisin" and "Julien Voisin".

**Priority actions**
1. Split `internal/googlereader/handler.go` by endpoint group.
2. Review `sanitizer.go` and `sanitizer_test.go` changes closely. It is security-sensitive and the most-changed source file.
3. Spread knowledge of `internal/api/` and `internal/ui/` through code reviews.
4. Extract shared helpers across the atom, rss and json adapters.

I checked that the hotspot files exist and spot-checked four revision counts against git. They matched.

💾 Saved to `.sourceatlas/history.md`

**Recommended next**
1. `/sourceatlas:impact "internal/googlereader/handler.go"`
2. `/sourceatlas:pattern "feed format adapter"`
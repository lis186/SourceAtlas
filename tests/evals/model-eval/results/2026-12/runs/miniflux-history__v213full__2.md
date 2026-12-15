🗺️ **SourceAtlas: History** — miniflux, last 12 months

**Period**: 2025-12-15 → 2026-09-16, 432 commits, 489 files, 41 authors. The last commit is dated 2026-09-16, so the last 3 months before today (2026-12-15) have no commits.

## Hotspots
I ranked these by LOC × changes and left out locale, `go.mod`/`go.sum` and `.po` files.

| # | File | Changes | LOC |
|---|---|---|---|
| 1 | `internal/googlereader/handler.go` | 24 | 1312 |
| 2 | `internal/database/migrations.go` | 14 | 1582 |
| 3 | `internal/reader/sanitizer/sanitizer.go` | 28 | 641 |
| 4 | `internal/config/options.go` | 11 | 1044 |
| 5 | `internal/storage/entry.go` | 14 | 707 |

- By change count alone, `sanitizer.go` is first with 28. It is security-sensitive HTML sanitising.
- `googlereader/handler.go` is the biggest risk: 24 changes, 1.3k lines and 6 authors.
- `migrations.go` is append-only, so its churn is expected.

## Temporal coupling
- The RSS, Atom 0.3, Atom 1.0 and JSON feed adapters change together 58–85% of the time. Sharing their mapping logic would reduce the number of places to edit.
- `miniflux.1` (the man page) co-changes with the config tests at 60%. Config options are documented by hand in several places, so a new option can miss one.
- Source and test pairs and the CI workflow files also couple strongly, which is expected.

## Contributors
- Frédéric Guillot is the main contributor in every area. He made 166 commits, plus 26 as "Fred". `jvoisin` made 97 and `gudvinr` 24. Dependabot made 61.
- I didn't merge author aliases such as "Fred", "fguillot" and "Frédéric Guillot".
- Bus factor is weakest in `internal/googlereader` and `internal/ui`. `internal/api` is better spread, with outside contributors.

## Priorities
1. Review the test coverage of `sanitizer.go` before the next change to it.
2. Split `googlereader/handler.go` by endpoint group and get a second reviewer on it.
3. Pull shared mapping logic out of the feed adapters.
4. Add a check that every config option appears in `miniflux.1`.

LOC figures come from the current checkout, not from the start of the period, so scores are indicative. Checks run: all 10 hotspot files exist, and the commit count matches code-maat. I didn't re-count per-file commits against git or confirm contributor names beyond what code-maat reported.

💾 Saved to `.sourceatlas/history.md`

**Next**: `/atlas.impact "internal/reader/sanitizer/sanitizer.go"`, `/atlas.flow "Google Reader API handler"`, `/atlas.pattern "feed adapter"`.
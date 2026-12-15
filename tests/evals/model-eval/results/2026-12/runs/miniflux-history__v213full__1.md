🗺️ **SourceAtlas: History**
📜 miniflux │ 12 months

**Period**: 2025-12-15 → 2026-09-16 (latest commit). **Commits**: 432. **Files**: 489. **Authors**: 41.

The report is saved to `.sourceatlas/history.md`. The repo is on a detached HEAD, so I ran the log with `--all`. Nothing was committed.

## Hotspots (LOC × changes)
| # | File | Changes | LOC | Score |
|---|---|--:|--:|--:|
| 1 | `internal/googlereader/handler.go` | 24 | 1312 | 31,488 |
| 2 | `internal/database/migrations.go` | 14 | 1582 | 22,148 |
| 3 | `internal/reader/sanitizer/sanitizer.go` | 28 | 641 | 17,948 |
| 4 | `internal/config/options.go` | 11 | 1044 | 11,484 |
| 5 | `internal/storage/entry.go` | 14 | 707 | 9,898 |

- **Biggest risk:** `googlereader/handler.go` is large, changes often, and has 6 authors.
- **Sanitizer:** `sanitizer.go` has the most changes of any source file (28). It handles HTML sanitising, so its tests matter.
- **Migrations:** `migrations.go` grows by design, so its churn is low-risk.
- **Dependencies:** `go.mod` (52 changes) and `go.sum` (49) mostly reflect dependabot bumps. Dependabot made 61 commits.

## Temporal coupling
- **Expected:** translation JSON files change together at 100%. Source and test pairs and `go.mod`/`go.sum` also move together.
- **Worth a look:** the rss, atom and json feed adapters change together 58–85% of the time. They probably share logic that could be extracted.
- **Config options:** `config/options.go`, its test and `miniflux.1` change together, which suggests a manual three-place update.
- **CI workflows:** the build, rpm, debian and docker workflows are coupled and could become reusable workflows.

## Knowledge map and bus factor
- **Concentration:** Frédéric Guillot makes about 65–75% of commits in `internal/api`, `internal/googlereader` and `internal/ui`.
- **Healthier areas:** `internal/reader` and `internal/storage` are shared between Frédéric Guillot and jvoisin.
- **Possible duplicate identities:** "Fred" and "Frédéric Guillot" may be the same person, as may "Julien Voisin" and jvoisin. I didn't verify this, so the counts are unmerged.

## Priorities
1. Split `googlereader/handler.go` by endpoint group and add tests around the auth paths.
2. Require test additions for sanitizer changes.
3. Extract shared logic from the feed adapters.
4. Add a second reviewer for `api`, `googlereader` and `ui`.

## Caveats
- Commit activity peaked in March 2026 (97 commits) and fell to 14 in August and 6 in September. I don't know the cause, so I wouldn't read it as a slowdown without checking.
- One commit in the log predates the cutoff, likely because of an author-date versus committer-date difference.
- Confidence is medium. I checked file existence, line counts and commit counts, but not the contributor identity merge.

**Next:** `/sourceatlas:impact "internal/googlereader/handler.go"`, `/sourceatlas:impact "internal/reader/sanitizer/sanitizer.go"`, `/sourceatlas:pattern "feed adapter"`.
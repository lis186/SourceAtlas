#!/usr/bin/env python3
"""Task matrix. `python3 tasks.py` prints TSV: task_id, repo, skill_args(cmd|args), base_prompt."""
BASE = {
    "overview": "Give me an overview of this codebase so I can get up to speed quickly: what the project is, its tech stack, "
                "architecture, main modules, and notable conventions or risks. Support claims with file:line evidence.",
    "pattern": "Show me how this codebase implements {x}, so I can follow the same approach when adding a new one: the best "
               "example files, key conventions, testing approach, pitfalls, and a step-by-step guide. Cite file:line.",
    "flow": "Trace the {x} flow in this codebase from its entry point through to its boundaries (network, database, storage), "
            "including main branches and error handling. Cite file:line for each step.",
    "impact": "If I change {x}, what is impacted? Find direct and indirect dependents, affected tests, and risks, and give me "
              "a checklist. Cite file:line.",
    "history": "Analyze the git history of the last 12 months: hotspots (most frequently changed files), temporal coupling "
               "(files that change together), recent contributors / knowledge map by area, and risks. Base it on actual git data.",
}
REPOS = {
    "umami":      {"pattern": "api endpoint", "flow": "user login",
                   "impact": "src/lib/auth.ts"},
    "Swiftfin":   {"pattern": "viewmodel", "flow": "user sign in to a Jellyfin server",
                   "impact": "UserSession"},
    "AntennaPod": {"pattern": "background worker", "flow": "episode download",
                   "impact": "FeedItem model"},
    "fastapi":    {"pattern": "dependency injection", "flow": "incoming request handling to a path operation and response serialization",
                   "impact": "solve_dependencies in fastapi/dependencies/utils.py"},
    # holdout (never used for skill iteration)
    "miniflux":   {"pattern": "third-party integration", "flow": "feed refresh",
                   "impact": "Entry model"},
}

# deps: (skill args, base prompt) — upgrade scenarios need a scenario-specific ask
DEPS = {
    "Swiftfin": ('"iOS 26"', "We plan to raise the minimum deployment target to iOS 26. Analyze what this affects: the current "
                 "target, availability checks that become removable, deprecated APIs in use and their replacements, new API "
                 "opportunities, third-party dependency compatibility, and a migration checklist. Cite file:line."),
    "AntennaPod": ('"Android API 36"', "We plan to raise targetSdk to Android API 36. Analyze what this affects: current "
                   "compile/target/min SDK, behavior changes that apply to this app, deprecated APIs in use and their "
                   "replacements, library compatibility, and a migration checklist. Cite file:line."),
    "fastapi": ('"pydantic"', "Inventory how this codebase depends on pydantic: version constraints, all usage points grouped "
                "by API/category with counts, version-specific or fragile usages, and what a pydantic upgrade would touch. "
                "Cite file:line."),
    "miniflux": ('"lib/pq"', "Inventory how this codebase depends on lib/pq: version constraints, all usage points grouped "
                 "by API/category with counts, version-specific or fragile usages, and what replacing or upgrading it would "
                 "touch. Cite file:line."),
}

# casual: one-line question a developer would actually type, no deliverable spec
CASUAL = {
    "overview": "What is this codebase and how is it structured?",
    "pattern": "How is {x} done in this codebase? I want to add a new one.",
    "flow": "How does {x} work in this codebase?",
    "impact": "What would break if I change {x}?",
    "history": "What does the git history tell us about this codebase?",
}
CASUAL_DEPS = {
    "Swiftfin": "What do we need to do to move to iOS 26?",
    "AntennaPod": "What do we need to do to move to Android API 36?",
    "fastapi": "How does this codebase use pydantic?",
    "miniflux": "How does this codebase use lib/pq?",
}

def casual(task_id):
    repo, cmd = task_id.rsplit("-", 1)
    if cmd == "deps": return CASUAL_DEPS[repo]
    return CASUAL[cmd].format(x=REPOS[repo].get(cmd))

def tasks():
    for repo, xs in REPOS.items():
        for cmd in ["overview", "pattern", "flow", "impact", "history"]:
            x = xs.get(cmd)
            args = f'"{x}"' if x else ('"last 12 months"' if cmd == "history" else "")
            yield f"{repo}-{cmd}", repo, cmd, args, BASE[cmd].format(x=x)
        if repo in DEPS:
            yield f"{repo}-deps", repo, "deps", *DEPS[repo]

if __name__ == "__main__":
    for t in tasks(): print("\t".join(t))

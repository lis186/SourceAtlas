"""Build v2.14 analysis commands from the C-line prompts: default save + --no-save, B-line triggers."""
import re, sys, os
C, W = sys.argv[1], sys.argv[2]
USE_WHEN = {
 "overview": 'Use when the user asks "what is this project", "give me an overview", "how is this codebase structured", "what tech stack does this use", or when onboarding to an unfamiliar codebase.',
 "pattern": 'Use when the user asks "how do I implement X here", "how does this project do X", "show me examples of X", "where is X implemented", or needs to follow existing conventions before writing new code.',
 "flow": 'Use when the user asks "how does X work", "what happens when X", "trace this flow", "where does this data come from", or "who calls X".',
 "impact": 'Use when the user asks "what will break if I change X", "what depends on X", "is it safe to modify X", or before making significant code changes.',
 "history": 'Use when the user asks "what are the hotspots", "what files always change together", "who knows this code", "bus factor", or wants to understand code evolution before refactoring.',
 "deps": 'Use when the user asks "upgrade to X", "migrate from X to Y", "what breaks if we upgrade", "how much work is the iOS / Android / React / Python migration", or wants to audit usage of a specific library.',
}
SAVE_OLD = "If `--save` is present, write"
SAVE_NEW = ("Print the complete answer in chat first; the saved file is a copy of it, never a replacement. "
            "Then, unless `--no-save` is given, write")
BRIEF = ("## --brief / --full\n\n`--brief`: list the 2–5 best example files, ranked, one line each on why, and stop (no save). "
         "`--full`, or neither flag: the full analysis below.\n\n")
def q(v): return "'" + v + "'" if '"' in v else '"' + v + '"'
for c in USE_WHEN:
    src = open(f"{C}/atlas.{c}.md").read()
    m = re.match(r"---\n(.*?)\n---\n", src, re.S); fm = dict(l.split(": ", 1) for l in m.group(1).splitlines()); body = src[m.end():]
    assert body.count(SAVE_OLD) == 1 and "## --save" in body, c
    body = body.replace("## --save", "## Save").replace(SAVE_OLD, SAVE_NEW)
    body = body.replace("ignore `--save` / `--force`", "ignore `--no-save` / `--force`")
    hint = fm["argument-hint"].replace("[--save]", "[--no-save]")
    tools = fm["allowed-tools"]
    if c == "pattern":
        hint = hint.replace("[--force]", "[--force] [--brief|--full]")
        body = body.replace("## What a good answer covers", BRIEF + "## What a good answer covers")
        assert BRIEF in body
    if c == "history": tools += ", AskUserQuestion"
    assert "--save" not in body.replace("--no-save", ""), c
    desc = fm["description"].rstrip(".") + ". " + USE_WHEN[c]
    for kind, out, ref in (("plugin", f"{W}/plugin/commands/{c}/SKILL.md", "/sourceatlas:"), ("local", f"{W}/.claude/commands/atlas.{c}.md", "/atlas.")):
        b = re.sub(r"`/atlas\.([a-z]+)", lambda m: "`" + ref + m.group(1), body)
        head = (f"name: {c}\n" if kind == "plugin" else "") + f"description: {desc}\nallowed-tools: {tools}\nargument-hint: {q(hint)}\n"
        open(out, "w").write(f"---\n{head}---\n{b}")
print("ok")

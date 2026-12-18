<p align="center">
  <img src="assets/banner.svg" alt="krit-engineer-skills: grill-with-docs → to-spec → to-tickets → implement → code-review (or start with wayfinder for foggy, multi-session builds), plus unslop for UI polish, and security-audit and skill-inspector" width="100%">
</p>

<p align="center">
  <a href="https://skills.sh/krit03w/krit-engineer-skills"><img src="https://skills.sh/b/krit03w/krit-engineer-skills" alt="Install count on skills.sh"></a>
  <img src="https://img.shields.io/badge/skills-20-8b5cf6?style=flat-square" alt="20 skills">
  <img src="https://img.shields.io/badge/format-SKILL.md-60a5fa?style=flat-square" alt="SKILL.md format">
  <img src="https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Copilot-38bdf8?style=flat-square" alt="Works with Claude Code, Codex, Cursor, Copilot">
  <img src="https://img.shields.io/badge/license-MIT-22d3ee?style=flat-square" alt="MIT license">
</p>

<p align="center">
  <a href="#-quickstart">Quickstart</a> ·
  <a href="#-the-core-flow">Core flow</a> ·
  <a href="#-all-skills">All skills</a> ·
  <a href="#-why-the-core-flow-exists">Why</a> ·
  <a href="#-contributing--forking">Contributing</a>
</p>

---

A standard engineering flow for shipping real products with AI coding
agents — **idea → filed GitHub issues → reviewed code** — instead of vibe
coding on feel. Built in the spirit of
[mattpocock/skills](https://github.com/mattpocock/skills) and
[utarn/engineer-skills](https://github.com/utarn/engineer-skills), adapted
and extended with real issue-tracker automation.

These are plain `SKILL.md` files: no lock-in, and they work with Claude
Code, Cursor, Codex, or Copilot. Fork it, delete what you don't need, edit
the rest.

## 🚀 Quickstart

Choose one installation method per agent. Installing the same skills directly
and through a plugin can give you duplicate entries. All three methods use
the same [skills directory](skills/). Each code block has a copy button on GitHub.

### skills.sh

[Browse the catalog](https://skills.sh/krit03w/krit-engineer-skills).
With Node.js installed, run this from your project to choose skills and agents.

```bash
npx skills@latest add Krit03W/krit-engineer-skills
```

To install every skill for your user account in Codex and Claude Code, run this instead.

```bash
npx skills@latest add Krit03W/krit-engineer-skills --skill "*" --global --agent codex claude-code -y
```

| Task | Command |
|---|---|
| Preview the list | `npx skills@latest add Krit03W/krit-engineer-skills --list` |
| Install one skill in the current project | `npx skills@latest add Krit03W/krit-engineer-skills --skill product-video` |
| Update this global collection | `npx skills@latest update -g --source Krit03W/krit-engineer-skills` |

### Claude Code Marketplace

Run both lines in a terminal to register this GitHub marketplace and install the bundle.

```bash
claude plugin marketplace add Krit03W/krit-engineer-skills
claude plugin install krit@krit-engineer-skills
```

Check the inventory with `claude plugin details krit@krit-engineer-skills`.
In a fresh Claude Code session, run `/krit:setup-krit-skills`.

To update the plugin, run these commands.

```bash
claude plugin marketplace update krit-engineer-skills
claude plugin update krit@krit-engineer-skills
```

### Codex Plugins

Use a Codex CLI with `codex plugin` support. Register the marketplace and install the bundle.

```bash
codex plugin marketplace add Krit03W/krit-engineer-skills
codex plugin add krit@krit-engineer-skills
```

Check `codex plugin list` for `krit@krit-engineer-skills`. Start a new
Codex session and select `$krit:setup-krit-skills` from the skills menu.
Restart the desktop app if the catalog is already open.

To refresh the marketplace and install the latest version, run these commands.

```bash
codex plugin marketplace upgrade krit-engineer-skills
codex plugin add krit@krit-engineer-skills
```

### First project

Run setup once in each project that uses the engineering workflow. It records
the tracker, labels and document paths in `CONTEXT.md`. The examples below
use short skill names. Use the matching prefix for your installation.

| Installation | Claude Code | Codex |
|---|---|---|
| skills.sh | `/setup-krit-skills` | `$setup-krit-skills` |
| Plugin | `/krit:setup-krit-skills` | `$krit:setup-krit-skills` |

See [requirements](#-requirements) for external tools used by individual skills.

## 🧭 The core flow

This is the spine. Run these in order for any real piece of work:

```
/grill-with-docs  →  /to-spec  →  /to-tickets  →  /implement  →  /code-review
```

| Skill | Invoked by | What it does |
|---|---|---|
| **`/setup-krit-skills`** | you | One-time repo config: tracker, repo, labels, doc paths. Run first. |
| **`/grill-with-docs`** | you | Interviews you about the work before any code exists, building and sharpening `CONTEXT.md` (shared vocabulary) and ADRs as it goes. |
| **`/to-spec`** | you | Turns the agreed conversation into a written spec at `docs/specs/<slug>.md`. No new questions; it writes down what was already decided. |
| **`/to-tickets`** | you | Slices the spec into vertical-slice tickets and **actually files them as GitHub/GitLab issues** (`gh issue create`), linked back to the spec. |
| **`implement`** | model | Picks up one ticket, claims it, builds it test-first (red-green-refactor), and commits with `Closes #<n>`. |
| **`/work-on-issues`** | you | Runs `implement` → `code-review` over every ready, unblocked ticket, stopping at the first blocking or ambiguous one. For burning down a backlog in one sitting. |
| **`code-review`** | model | Reviews a diff or PR against the spec's acceptance criteria *and* general code-design standards (deep modules, no dead code, real tests). |
| **`tdd`** | model | Reference: the red-green-refactor discipline `implement` runs on. |

> [!NOTE]
> Small, single-session work can skip straight from `grill-with-docs` to
> `implement`. `to-spec` and `to-tickets` earn their keep on anything that
> needs more than one sitting or more than one person.

## 🧰 All skills

Everything outside the core flow is optional. Each helper works on its own,
so skip any you never reach for and the core flow still works the same.

### 🗺️ Shaping & improving

| Skill | What it does |
|---|---|
| **`/wayfinder`** | For a greenfield project or a build spanning many sessions where the route is still foggy. Charts the effort as a map of **decision tickets** and resolves them one at a time until only implementation remains, then hands off to `to-spec` → `to-tickets`. Not for a single well-scoped feature; use `grill-with-docs` for that. |
| **`improve-codebase-architecture`** | Scans a codebase (or the part you point at) for deepening opportunities, presents them as a visual HTML report, then walks the one you pick through `grill-with-docs`. For codebases with history and friction, not new work. |

### 🤖 AI-agent helpers

If the project involves an AI agent, RAG pipeline, or MCP server,
`grill-with-docs` already pulls in agent-specific interview questions (data
boundary, tool boundary, guardrails, eval criteria). These helpers go
further for that kind of work:

| Skill | What it does |
|---|---|
| **`rag-pipeline-review`** | Audits chunking, embedding, retrieval, and reranking config against common RAG failure modes. |
| **`mcp-server-scaffold`** | Scaffolds a new MCP server with consistent tool naming, schemas, and error handling. |
| **`agent-eval-loop`** | Before/after comparison against a golden test set whenever a prompt, RAG, or graph change ships, instead of shipping on vibes. |

### 🎨 Design & research

| Skill | What it does |
|---|---|
| **`research`** | Hands a research question to a background agent that reads primary sources and writes cited findings to a Markdown file, so you can keep working. |
| **`codebase-design`** | Shared vocabulary for designing deep modules (module, interface, depth, seam, adapter, leverage, locality). Used by `improve-codebase-architecture`, and useful directly whenever a module's interface needs shaping. |
| **`prototype`** | Builds throwaway code to answer a design question: a single HTML file to sanity-check a state model, or several toggleable UI variations to answer "what should this look like?" |
| **[`product-video`](skills/product-video/SKILL.md)** | Creates and revises product demos, app walkthroughs and launch videos with editable HyperFrames scenes, Thai subtitles and optional preservation of the original audio. |

### 🖌️ UI polish

Vendored unchanged from upstream, with an `UPSTREAM.md` holding the pinned
commit and how to update it.

| Skill | Source | What it does |
|---|---|---|
| **`unslop`** | [heydamir/unslop](https://github.com/heydamir/unslop) · CC BY 4.0 | Turns vibecoded, AI-looking UI (purple gradients, glows, emoji labels, uneven spacing) into a designed interface with its own character. Audits the screen, sets a direction from the product, then fixes spacing, color, icons, copy, type, layout, details, visuals and motion in that order. Optional scripts need Playwright (and ffmpeg for the story video). Created by Damir Sokolovsky. |

### 🛡️ Security

Vendored unchanged from their upstream repos. Each folder has an
`UPSTREAM.md` with the pinned commit and how to update it.

| Skill | Source | What it does |
|---|---|---|
| **`security-audit`** | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) · MIT | Guidance mode for security questions and focused reviews. Runs the full six-phase audit (recon → coverage-led hunting → adversarial validation → `findings.json` → independent verification → report) only when you explicitly ask to audit or pen-test a codebase. Needs Node.js for its validators and an OS-enforced sandbox before it will run target code. |
| **`skill-inspector`** | [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) · Apache 2.0 | Reviews an agent skill before you install it: a static `skillspector` scan plus a source-aware semantic review, ending in `APPROVE` / `CAUTION` / `REJECT`. Install the CLI separately (`uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git`); without it the skill does a manual review only. |

## 💡 Why the core flow exists

- **`grill-with-docs`** closes the #1 cause of bad AI-generated code: a
  gap between what you meant and what the agent built.
- **`to-tickets`** stops planning from staying trapped in chat. Work that
  isn't a real, assignable, trackable issue tends to get reinvented or
  forgotten by the next session.
- **`implement` + `tdd`** give the agent a feedback loop, so "looks right"
  is replaced by "the test proves it."
- **`code-review`** catches code that satisfies the letter of the spec but
  is still a shallow, hard-to-change mess.

## 📋 Requirements

- **`product-video`** uses Python 3 for the bundled helpers, Node.js and
  HyperFrames for rendering, and FFmpeg with FFprobe for media export.
  See the [production guide](skills/product-video/references/production.md)
  for the sample brief and export commands.

- **`gh` CLI**, installed and authenticated (`gh auth status`), for GitHub
  issue creation, or **`glab`** for GitLab. Without either, `to-tickets`
  falls back to local Markdown under `docs/tickets/`.
- **Node.js** for `security-audit`'s validators, and the **`skillspector`**
  CLI for `skill-inspector`'s static scan. Both are only needed for those
  skills.

## 🤝 Contributing / forking

Add new skills to a group in [skills.sh.json](skills.sh.json) and update
the skill count above. Both plugin catalogs point to the repository root.
When releasing changes, bump the version in `package.json`, `plugin.json`
and `.claude-plugin/plugin.json` together so cached installs can update.
Run `node scripts/check-distribution.mjs` before publishing.

Each skill lives at `skills/<skill-name>/SKILL.md`, and the folder name must
match the `name:` field in that file's frontmatter. See
[Anthropic's Agent Skills docs](https://docs.claude.com/en/docs/build-with-claude/agent-skills)
for the format. Test any new or edited skill against a few real prompts
before treating it as done: an untested skill is a draft.

---

<p align="center">
  <sub>MIT licensed. Vendored skills keep their own licenses; see each skill's <code>LICENSE</code>.</sub>
</p>

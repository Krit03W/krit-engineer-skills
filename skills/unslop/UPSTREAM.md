# Upstream

This folder is vendored unchanged from [heydamir/unslop](https://github.com/heydamir/unslop)
(`skills/unslop/`) at commit
`620163eedb3529d9cd23a3994ed8d287d06f760d` (2026-11-15).
Created by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)).
Licensed CC BY 4.0 — see [LICENSE](LICENSE). Keep this credit in any copy
or adaptation.

Only the skill folder is vendored. Upstream's `examples/`, `test/` and
`.claude-plugin/` are left out.

The helper scripts are optional. `scripts/snapshot.mjs` (save a live page)
needs Playwright; `scripts/story.mjs` (render the before/after story video)
needs Playwright and ffmpeg:

```bash
npm install -D playwright && npx playwright install chromium
```

To update: copy upstream's `skills/unslop/` over this folder (keep this
`UPSTREAM.md` and `LICENSE`), then bump the commit above.

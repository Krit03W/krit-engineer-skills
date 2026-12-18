# Local production

Use a fresh work area per version. Set P to this skill's absolute directory. The two Python helpers use the standard library, with FFmpeg and FFprobe required for media export. They do not call a generation service. Use the loaded HyperFrames launcher from the project, following its installation and version rules. The following example uses the standalone launcher under the shared global skills directory. If installed elsewhere, set P and HF to their actual paths before running it. For a plugin-managed launcher omit the version flags. If only a project CLI is available, replace product_hf with its local command and check supported flags first. Never execute scripts from an unreviewed incoming project.

```sh
P="${P:-$HOME/.agents/skills/product-video}"
HF="${HF:-$HOME/.agents/skills/hyperframes/scripts/plugin-cli.mjs}"
VERSION="$(node "$HF" --cli-version latest --version)"
product_hf() { node "$HF" --cli-version "$VERSION" "$@"; }
product_hf doctor --json
```

## Start a new cut

The optional starter builds real HTML and GSAP timelines. Use it when supplied stills or before/after screen pairs are useful. For a recording-led film or a revision, work in a copy of the real project and skip the generator. Use the installed HyperFrames skills for timed video, live overlays and sound.

```sh
mkdir -p inputs
cp "$P/assets/brief.json" inputs/brief.json
# Replace the fictional sample text and supply approved assets first.
product_hf init film-v1 --skip-skills --skill=hyperframes --non-interactive
python3 "$P/scripts/story.py" inputs/brief.json film-v1
```

The example only contains a schema with illustrative copy. Supply local files beside the brief using simple ASCII basenames. Use a licensed font supporting the chosen language, e.g. a Thai semibold TTF. Colors are dark ground, brand midtone, bright accent. Layout is landscape (1920×1080), portrait (1080×1920) or square (1080×1080). Set fps and total seconds to an integral frame count. An optional mix field names a local M4A, MP3, WAV or AAC file. Check its duration first. Omit for silent drafts or separate voice and music tracks added in HTML.

Shots begin at absolute start seconds, first at zero. Each starter shot must last at least one second. Use unique lowercase IDs and one to three short headline lines. Optional size sets headline pixels. The kinds are hero (brand), detail (light background), and cta (centered). Image formats are PNG, JPEG or WebP. The optional after image appears at change seconds within that shot. Focus is [horizontal percent, vertical percent, zoom] in the displayed container. Inspect cropping. Caption triples are absolute [start, end, display text] in seconds. Omit captions for a caption-free film. The helper expects an untouched blank scaffold with the Title heading. If the installed scaffold has changed, inspect its markup and adapt in a copy.

Continue editing the generated compositions, building the actual demonstration, transitions and CTA. Make repeated tasks distinct. For vertical layouts, recompose and shorten text to avoid clipping or platform controls. Keep the brief outside the deliverable. Store the final display copy and timing in the HTML.

## Review and render

Run from inside the project. Select the orientation, resolution and frame rate according to the request. For a landscape 4K master set the resolution below. For a native 1080p output omit --resolution. The preview command leaves the browser closed.

```sh
product_hf check --json
product_hf snapshot --review
product_hf preview --background --no-open
product_hf render --fps 30 --resolution landscape-4k --quality delivery -o ../render.mp4
```

Inspect the sheets, correct problems, and recheck before rendering. For a full delivery request, render after review. Use FFprobe on the actual files. Verify first and last frames, action beats, old and new text, CTA, captions and audible sync. Measure levels and listen for clipping, quiet speech and bad joins.

## Keep the approved mix and package

These examples assume the finished edit and previous mix have the same duration and start at zero. The export helper supports single-video constant-frame-rate MP4 and a single AAC mix for exact preservation. Check inputs before use. It compares encoded audio SHA-256, start, duration, rate and channels. It refuses mismatched timing or existing output paths. Never force duration with -shortest. If retaining the mix, also use it for project preview with no second playing audio layer.

```sh
python3 "$P/scripts/deliver.py" export ../render.mp4 ../Master.mp4 --keep-mix ../approved.mp4
python3 "$P/scripts/deliver.py" export ../Master.mp4 ../Posting.mp4 --hd
python3 "$P/scripts/deliver.py" srt compositions/captions.html subtitles.th.srt
python3 "$P/scripts/deliver.py" pack . ../Editable.zip --include subtitles.th.srt
```

Without --keep-mix the export uses the render audio, if present. --hd makes a Lanczos downscale to a 1080 px short edge and keeps the audio. For a spelling-only revision add --baseline /path/to/old/captions.html to srt. It checks timestamps and lists changed line numbers. The SRT parser expects static .cap elements with data-start and data-duration in a caption composition starting at zero.

Pack includes the index, standard project metadata, review documents and static assets/ and compositions/ references. Repeat --include for approved extras such as separate voice stems. Use relative paths inside the project. Inspect the ZIP's file list and test it in a clean directory. Check external dependencies such as GSAP via CDN. Do not ship hidden caches, account data, unredacted screen captures or unused takes. For other structures curate a separate clean project manually.

Portrait projects use a conservative shared safe area for short-form platforms. The starter keeps key graphics inside x=120–780 and y=288–1248 at rest. Check the actual rendered text for overflow and shorten each phrase if it crosses the guide. For full-frame portrait playback without social overlays, adjust the composition to use the available height. Inspect the first frame, transition midpoints and CTA after any change.

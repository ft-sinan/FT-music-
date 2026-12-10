# FT Music — website

A single self-contained page for FT Music: the app's own look (dark `#0c0c0c`
surfaces, cream/red web motif, the `web_arcs_icon` mark redrawn as inline SVG),
live release data, and ABI-matched signed-APK download buttons.

One file, no build step, no dependencies: `index.html`.

## Run it locally

Any static server works:

    python3 -m http.server 8080        # then open http://localhost:8080

or just double-click the file — it also works from `file://`.

## Deploy

Upload `index.html` anywhere that serves static files (Vercel, Netlify, a VPS,
object storage). On Vercel: create a project, set **Root Directory** to
`website`, **Framework Preset** to *Other* / *None*, and deploy.

## What is live and what is baked in

- **Live:** one request to
  `https://api.github.com/repos/ft-sinan/FT-music-/releases?per_page=5` fills the
  version pill, publish date, five signed-APK cards (name, size, link), release
  notes (rendered by a small escape-first Markdown renderer), and recent-release
  links. It selects the newest published release, including pre-releases
  (unlike GitHub's `/releases/latest` endpoint, which omits them), and labels a
  pre-release as not yet verified for stable use. GitHub's API sends
  `Access-Control-Allow-Origin: *`, so this works from any origin with no
  backend. Unauthenticated calls are capped at 60/hour per visitor IP.
- **Recommended ABI:** on Chromium browsers the page reads
  `navigator.userAgentData` (architecture + bitness) to preselect
  arm64-v8a / armeabi-v7a / x86 / x86_64; everyone else is pointed at
  **universal**. Desktop visitors get a note that FT Music is an Android app.
- **Baked in:** if GitHub is offline, rate-limited, or blocked, the page uses a
  hard-coded snapshot of the newest release whose signed assets are confirmed
  live. The current snapshot is v0.8.1, with exact asset names and sizes, working
  links, and a concise notes summary; it deliberately does not invent a publish
  date or point at a pre-release that has not finished publishing. After a new
  release is live, update the `FALLBACK` object and its notes in the inline
  `<script>` so offline downloads track the newest signed build.

## Honesty rules this page follows

- Only files named `FT-Music-v<version>-<abi>.apk` are offered; the page states
  plainly that CI artifacts named `ft-unsigned-*` never install.
- The footer carries the Echo Music fork attribution and GPLv3 notice, matching
  `android/UPSTREAM.md`.

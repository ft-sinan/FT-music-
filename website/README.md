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

- **Live:** the page fetches `https://api.github.com/repos/ft-sinan/FT-music-/releases/latest`
  to fill the version pill, publish date, the five signed-APK cards (name, size,
  link) and the release notes (rendered by a small escape-first Markdown
  renderer). It also lists recent releases at the bottom of the changelog.
  GitHub's API sends `Access-Control-Allow-Origin: *`, so this works from any
  origin with no backend. Unauthenticated calls are capped at 60/hour per
  visitor IP.
- **Recommended ABI:** on Chromium browsers the page reads
  `navigator.userAgentData` (architecture + bitness) to preselect
  arm64-v8a / armeabi-v7a / x86 / x86_64; everyone else is pointed at
  **universal**. Desktop visitors get a note that FT Music is an Android app.
- **Baked in:** if the GitHub call fails (offline, rate-limited, blocked), the
  page falls back to a hard-coded snapshot of v0.8.1 — asset names, sizes and
  links plus a short notes summary — so the download buttons still work.
  Update the `FALLBACK` object at the top of the inline `<script>` after each
  release if you want the offline copy to track.

## Honesty rules this page follows

- Only files named `FT-Music-v<version>-<abi>.apk` are offered; the page states
  plainly that CI artifacts named `ft-unsigned-*` never install.
- The footer carries the Echo Music fork attribution and GPLv3 notice, matching
  `android/UPSTREAM.md`.

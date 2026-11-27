# disain-eelvaated

Temporary, public design previews (GitHub Pages). Managed automatically from the private design repo
with the `/share`, `/share-list` and `/share-remove` Claude Code skills. Do not edit by hand.

- Each preview is a GitHub Release (zip of the design's HTML pages + `expires:` date in the notes).
- `.github/workflows/publish.yml` rebuilds the site from all active releases on every share/removal and daily at 03:17 UTC,
  deleting expired releases.
- Pages are marked `noindex`; `robots.txt` blocks crawlers. Anyone with a link can still open a preview until it expires.

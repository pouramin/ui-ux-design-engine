# Security

The skill's tools run locally. They make no network requests and send no telemetry; the rendered
tools start a static server bound to `127.0.0.1` only and launch a local Chromium. They read the
files you point them at and write only to the output paths you give.

Things worth knowing:
- `--browser-path` / `UIUX_BROWSER_PATH` executes the program you name. Do not set it from untrusted input.
- Pages you audit are loaded in Chromium; do not point the tools at pages you do not trust.

**Reporting a vulnerability:** use GitHub's "Report a vulnerability" under the Security tab, or open
an issue that says a security problem exists without exploit details. Only the latest release is supported.

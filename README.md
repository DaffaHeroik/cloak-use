# cloak-use

**Text-first browser automation for AI agents.** `cloak-use` connects to a local Chromium-based browser over Chrome DevTools Protocol (CDP), reads pages through their accessibility tree, and exposes browser actions through an MCP server, Python module, and CLI.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org)
[![CI](https://github.com/DaffaHeroik/cloak-use/actions/workflows/ci.yml/badge.svg)](https://github.com/DaffaHeroik/cloak-use/actions/workflows/ci.yml)
[![MCP](https://img.shields.io/badge/MCP-server-0e1618.svg)](https://modelcontextprotocol.io)

## Quick start

### 1. Install

```bash
git clone https://github.com/DaffaHeroik/cloak-use.git
cd cloak-use
python3 -m venv .venv
source .venv/bin/activate             # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

### 2. Start Chromium with CDP enabled

Start a **separate browser profile** for automation, rather than exposing your everyday profile. Example for Chromium on Linux:

```bash
chromium --remote-debugging-port=9222 --user-data-dir="$HOME/.cloak-use/chrome-profile"
```

Use the equivalent Chromium command for your OS. Keep the debugging port bound to localhost and do not expose it to an untrusted network. `cloak-use` expects CDP at `127.0.0.1:9222` by default; configure `CLOAK_HOST` and `CLOAK_PORT` to use another endpoint.

Check the connection:

```bash
python setup_check.py
python server.py call browser_status '{}'
```

### 3. Run the demo

With the CDP-enabled browser running, open a second terminal in the repository:

```bash
source .venv/bin/activate
python examples/demo.py
```

The demo serves a small local fixture, opens it in the browser, reads its accessibility tree, and prints the resulting text. It does not submit forms or access a real account. To try the live browser against a site yourself, navigate your automation browser to that site and run `python server.py call read_page '{}'`.

### 4. Connect an MCP client

Configure your MCP client to launch the server from this checkout. Example shape for clients that use `command` and `args`:

```json
{
  "mcpServers": {
    "cloak-use": {
      "command": "/absolute/path/to/cloak-use/.venv/bin/python",
      "args": ["/absolute/path/to/cloak-use/server.py", "serve"]
    }
  }
}
```

Client configuration varies; use the equivalent local-stdio MCP configuration for your client. The server connects to the browser endpoint above.

## What it provides

- **Accessibility-tree reading:** `read_page` returns structured text and controls; choose `interactive`, `text`, or `all` content.
- **Browser control:** navigate, inspect tabs, click by visible text, fill fields, select options, scroll, and wait for text.
- **CDP network inspection:** tools such as `api_snapshot` and `watch_response` can inspect responses from the attached page.
- **Optional session helpers:** save/restore cookies and use the credential-vault/auth helpers.
- **Optional integrations:** Gmail and Microsoft To Do readers use their own OAuth setup.

Useful tools include `browser_status`, `list_tabs`, `open_tab`, `attach_tab`, `goto`, `goto_fast`, `read_page`, `click_text`, `fill`, `wait_for_text`, `api_snapshot`, and `screenshot`. See the tool definitions in [`server.py`](server.py) for the current complete list and arguments.

CLI examples:

```bash
python server.py call browser_status '{}'
python server.py call read_page '{"include":"interactive","max_nodes":100}'
```

Python example:

```python
import cloak

cloak.attach(url_contains="example.com")
page = cloak.read_page(include="interactive", max_nodes=100)
print(page["title"])
print("\n".join(page["lines"]))
```

## Reproducible benchmark

The repository includes a benchmark harness and a deterministic local HTML fixture. It measures `read_page` and navigation-plus-read timings against your own Chromium/CDP setup; it does **not** claim a universal speed or cost advantage.

```bash
# Terminal 1: serve the fixture from the repository root
python -m http.server 8765 --bind 127.0.0.1 --directory examples

# Terminal 2: start Chromium with --remote-debugging-port=9222, then:
python benchmarks/run.py
```

The script opens the fixture in a new tab. Set `CLOAK_BENCH_URL` to another controlled page if needed. Set `BENCH_WARMUPS` (default `3`) and `BENCH_ITERATIONS` (default `20`) to adjust the run. Results are JSON with sample count, median, p95, and output character count; character count is only a size proxy, **not** a model-token count.

For comparisons, keep the same machine, browser version, fixture, CDP endpoint, network conditions, and warm-up/iteration counts. Run each configuration at least three times, report each run and its median/p95, and note whether the browser cache is warm. Do not compare results from different pages or treat a local fixture result as a real-site guarantee. Navigation and page rendering are inherently variable.

## Security notes

- CDP grants powerful control over the attached browser, including access to logged-in sessions. Use a dedicated profile and bind CDP to localhost.
- `eval` can execute arbitrary JavaScript in the attached page. Only attach to sites you trust.
- The built-in vault uses XOR obfuscation, not cryptographic encryption. Do not store sensitive credentials there; use a proper secret manager.
- Authentication helpers fill detected login fields but do not automatically submit them. Review actions before submitting forms.
- Browser automation may expose page content and account data to the MCP client you configure. Review that client's data handling.

## Development

```bash
python tests/test_smoke.py
```

Issues and pull requests are welcome. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## License

MIT. See [`LICENSE`](LICENSE).

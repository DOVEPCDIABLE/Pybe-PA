# Pybe PA

**Your local desktop personal assistant — Windows and Mac, with a floating companion.**

Pybe connects local Ollama agents, Yogurt meetings, selected files, saved preferences and optional Outlook context. Free and open source. No cloud AI key or AI subscription required.

## Download the desktop app

[Download Windows EXE or Apple Silicon Mac app](https://github.com/DOVEPCDIABLE/Pybe-PA/releases/tag/desktop-preview).

- **Windows x64:** download `Pybe-PA-Windows-x64.exe` and open it. Python is bundled. Microsoft WebView2 Runtime is required; Pybe prompts with the official download page if it is missing.
- **Apple Silicon Mac:** unzip `Pybe-PA-macOS-arm64.zip` and move `Pybe-PA.app` into Applications. Python is bundled. Use macOS 14.4+ for Yogurt compatibility.
- Preview builds are unsigned and not notarized. Your OS may require approval before opening them. Pybe does not disable OS protections.

The desktop window uses the system web renderer inside the app. It does not open a browser for the assistant. Download links open the official supplier's page in your browser.

### One-command installation

**Windows PowerShell — downloads the native EXE, verifies its published SHA-256, and creates a desktop shortcut. No Python installation needed:**

```powershell
irm https://raw.githubusercontent.com/DOVEPCDIABLE/Pybe-PA/main/scripts/install-windows.ps1 | iex
```

**Mac Terminal — source install with a dedicated desktop environment (Python 3.9+ required):**

```bash
curl -fsSL https://raw.githubusercontent.com/DOVEPCDIABLE/Pybe-PA/main/scripts/install-mac.sh | bash
```

The commands execute this repository's scripts; you can download and inspect them first. They install into `~/Pybe-PA` and refuse to overwrite an existing folder. Set `PYBE_INSTALL_DIR` for a different destination. The Mac source installer downloads desktop dependencies, then opens a native window. Double-click `scripts/launch-mac.command` to launch it again. The Windows EXE installer needs an available `desktop-preview` release; it reports a download failure if the first build is still running.

## First-run setup

Pybe opens **Your assistant's essentials** automatically, checks dependencies at launch and every 15 seconds, and provides a Recheck button.

| Component | What Pybe checks | What you can do |
|---|---|---|
| Ollama | Known installation paths / CLI, then the local API | Download from Ollama, start an installed copy, or recheck |
| Local model | Selected model is present in Ollama's model list | Download the selected model inside Pybe; status updates while downloading |
| Yogurt | Known installation paths and its local MCP connection | Download, open, enable AI-app access, then connect |
| WebView2 on Windows | Installed runtime registration | Native startup prompts for the official Microsoft download if missing |
| Desktop support in a source install | `pywebview` availability | Install the desktop extra using the command below |

Custom app locations may not be detected. Install into the supplier's normal location; Ollama's running API and Yogurt's running local endpoint can also establish availability. Pybe distinguishes an installed app from a working connection. A downloaded model is required for offline AI. Installation and model downloads need internet.

Ollama is required for AI replies. Yogurt is required for recording and direct meeting import; the rest of Pybe remains usable without it. Outlook is optional. Pybe opens download pages and starts installed apps only when you press their buttons; it does not silently install external software or record meetings.

## Floating assistant

In the native main window choose **Float assistant ↗**. A compact, movable, resizable, always-on-top window opens beside your other work. It supports agent requests and pasted meeting text and shares settings, knowledge, preferences and history with the main window. Repeated clicks focus the existing floating window. Close it independently; closing the main app closes its floating window and stops the local server.

Start with both windows from source using `python -m pybe --floating`. Always-on-top behaviour is controlled by the operating system.

## Connect Yogurt directly

1. Install and open [Yogurt](https://github.com/FrigadeHQ/yogurt/releases/latest) using the setup card.
2. In **Yogurt → Settings → AI apps**, enable access. You do not need to enable permission for AI apps to make changes.
3. In **Pybe → Connections → Yogurt**, choose **Connect & list meetings**.
4. Select a meeting and choose **Import selected meeting**. Pybe reads its notes, summary, calendar context and transcript into local Knowledge. Reimporting updates that same meeting rather than creating a duplicate.
5. Ask the Meeting agent about that meeting, or use **Workflow: meeting → plan**. For precise coverage, paste a full transcript as supporting text; reference retrieval otherwise selects matching excerpts.

Pybe uses Yogurt's local MCP socket on Mac/Linux and its named pipe on Windows. Only `list_meetings`, `get_meeting` and `get_transcript` are exposed by this connector. It never starts recording or changes meetings. Listing is limited to the latest 20 meetings; import is selected by you and limited to 200,000 characters. A reachability check uses initialization/ping without reading meeting content; listing confirms whether Yogurt grants access. Older incompatible Yogurt versions can still use Markdown export/import.

Imported meeting copies remain in Pybe until deleted, including after Yogurt access is switched off. The connector does not continuously mirror recordings, deleted meetings or subsequent edits. No private meeting data is included in this repository or build tests.

## Files, memory and workflows

- Add specific project or export folders in **Connections**, save, then choose **Index selected folders** in Knowledge.
- Import UTF-8 text, Markdown, CSV, JSON, ICS or log files. PDF/DOCX parsing and OCR are not included.
- Choose everyday assistance, meeting minutes, document questions or planning. The agents are specialist prompts using your selected Ollama model.
- Run **meeting → plan** or **documents → plan** to pass output between agents. Each step is visible.
- Save preferences in **Personal memory**. This is explicit learning through saved context, not model fine-tuning or background PC observation.
- Review generated details and download answers as Markdown. The model cannot send mail, execute shell commands, click your PC or modify source files.

Retrieval is keyword-ranked and supplies up to four matching text excerpts with source titles. Indexing is read-only, excludes hidden files and symlinks, and limits each pass to 1,000 candidate text files / 200 KB per file. Reindex after source files change. Removing an allowed folder deletes its indexed documents. Deleting a document alone does not prevent it returning on a later index while its source folder remains connected.

## Optional Outlook connection

Local AI and Yogurt do not require a Microsoft account. Outlook imports need your own public-client application registration and user sign-in:

1. Register an application in [Microsoft Entra](https://entra.microsoft.com/). Select the account audience you need; use organizational and personal accounts for both work/school and Outlook.com support.
2. Enable **Allow public client flows** under Authentication.
3. Add delegated Graph permissions **Mail.Read** and **Calendars.Read**. Your organization may require admin consent or block device-code sign-in.
4. Paste the client ID into Pybe Connections, choose **Connect Outlook**, and complete Microsoft's device-code sign-in.
5. Choose **Import calendar & inbox**: up to 50 events for the next seven days and 20 recent inbox previews. No mail/calendar writes or attachment downloads.

Tokens remain in memory until disconnect, expiry or app exit. No refresh tokens are requested. Imported snapshots remain until deleted; moved/deleted items are not automatically purged. Delete prior imports before switching accounts, because account-separated storage is not implemented. Authenticated Outlook behaviour requires testing with your account.

## Developer setup and explicit browser mode

```bash
git clone https://github.com/DOVEPCDIABLE/Pybe-PA.git
cd Pybe-PA
python3 -m venv .venv
.venv/bin/python -m pip install '.[desktop]'
.venv/bin/python -m pybe
```

On Windows use `py -3 -m venv .venv`, then `.venv\Scripts\python.exe -m pip install ".[desktop]"` and `.venv\Scripts\python.exe -m pybe`. A Windows source bootstrap is also available as `scripts/install-windows-source.ps1`.

Default launch is native desktop. Desktop dependencies missing? Pybe reports that explicitly. **Browser mode is opt-in:** `python -m pybe --browser`. `--no-browser` starts a headless local server and prints its private URL. `--port` selects a port; the default chooses a free loopback port.

## Build the EXE / Mac app

Build on the target OS with Python 3.12:

```bash
python -m pip install '.[desktop,build]'
python scripts/build-desktop.py
```

Windows output: `dist/Pybe-PA.exe` (single file, no console). Mac output: `dist/Pybe-PA.app`. These include Python, the UI and desktop dependencies; Ollama models and Yogurt remain separate downloads.

[Desktop build CI](https://github.com/DOVEPCDIABLE/Pybe-PA/actions/workflows/desktop.yml) builds Windows x64 and Apple Silicon Mac artifacts, runs an offline packaged-app smoke check, publishes checksums, and uploads both to the `desktop-preview` prerelease after both succeed. Source tests also run on Windows, Mac and Linux with Python 3.9/3.12. Build/smoke success does not establish GUI behaviour on every user's computer.

```bash
python -m unittest discover -s tests -v
python -m pybe --self-check
```

The self-check requires desktop dependencies and checks packaged imports, local storage and bundled UI resources without opening a window or reading personal data.

## Storage and privacy

Configuration, documents, preferences and runs live in `~/.pybe` (Windows `%USERPROFILE%\.pybe`). Set `PYBE_HOME` to change the location. Storage is plain-text SQLite/config protected by your OS account and disk security. Back up this directory if needed. Imported text may appear in saved runs: delete those separately if you remove knowledge. SQLite deletion is logical, not secure erasure.

An internal server listens only on `127.0.0.1` with a random per-launch API token and Host/Origin checks. The native renderer uses this server inside its window. Do not share a browser-mode launch URL or expose the service through a tunnel. The native UI has no general shell bridge. Download/start actions use a fixed application allowlist.

AI requests go only to `127.0.0.1:11434`; there is no cloud AI fallback. Yogurt reads remain local. Outlook requests occur when you connect/import. No telemetry, remote fonts or CDN scripts. To uninstall, remove the Pybe application; remove `~/.pybe` separately only if you intend to erase saved data. Ollama, Yogurt and their models remain independent.

See [the assistant flow](docs/FLOW.md). Future work includes reviewed desktop actions, speech input, additional document formats and configurable scheduling.

## Upstream references

- [Ollama local API](https://docs.ollama.com/api/chat)
- [Yogurt source, downloads and AI-app access](https://github.com/FrigadeHQ/yogurt)
- [pywebview native windows](https://pywebview.flowrl.com/api/)
- [Microsoft device authorization flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-device-code)

MIT license. Ollama, Yogurt, desktop dependencies and individual models retain their own licenses.

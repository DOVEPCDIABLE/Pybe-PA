# Pybe PA

**A personal assistant on your computer. Local at heart. Connected by choice.**

Pybe brings local Ollama agents, your documents, Yogurt meeting exports, saved preferences and optional Outlook context into one browser workspace on Windows and macOS. Free, open source, no AI subscription or cloud AI key required.

> Version 0.1: working local assistant and text workflows. It drafts answers and plans. Desktop clicking, background observation, sending email, live Yogurt MCP and unattended automation are future work.

## Install from GitHub

Install **Python 3.9+** first ([Windows](https://www.python.org/downloads/windows/), [Mac](https://www.python.org/downloads/macos/)). On Windows include the Python launcher. Install [Ollama](https://ollama.com/download) for local AI. The scripts download this repository, prepare a small local model when Ollama is available, and open the app. Initial source/model downloads need internet; inference runs offline afterwards.

**Mac — Terminal:**

```bash
curl -fsSL https://raw.githubusercontent.com/DOVEPCDIABLE/Pybe-PA/main/scripts/install-mac.sh | bash
```

**Windows — PowerShell:**

```powershell
irm https://raw.githubusercontent.com/DOVEPCDIABLE/Pybe-PA/main/scripts/install-windows.ps1 | iex
```

These commands execute this repository's installer. You can download and read the scripts first. They install Pybe to `~/Pybe-PA`; they open the official Ollama download page if Ollama is absent. Python and Ollama installation may require OS interaction. They never overwrite an existing install directory. Set `PYBE_INSTALL_DIR` to select a different destination.

Launch again by double-clicking `scripts/launch-mac.command` or `scripts/launch-windows.cmd`. The private URL opens automatically. Keep the terminal open; Ctrl+C stops the server. No administrator access is needed for Pybe.

**Manual / developer installation:**

```bash
git clone https://github.com/DOVEPCDIABLE/Pybe-PA.git
cd Pybe-PA
ollama pull qwen3:0.6b
python3 -m pybe
```

Use `py -3 -m pybe` on Windows. Start Ollama first. Optional: `python3 -m pip install .` adds the `pybe` command. Pybe itself has no runtime Python dependencies.

## Your first workflow

1. Open **Connections** and confirm your model. `qwen3:0.6b` is a lightweight starting point; larger local models may give better answers if your hardware supports them.
2. Add specific project or export folders, one absolute path per line. Save, then choose **Index selected folders** in Knowledge.
3. Record your meeting in [Yogurt](https://github.com/FrigadeHQ/yogurt/releases). Export notes/transcripts as Markdown. Import the export into Knowledge or paste it into supporting text in the workspace.
4. Select **Workflow: meeting → plan**, ask for follow-up actions, and add the transcript as supporting text for reliable coverage of that meeting.
5. Review the output and save it as Markdown. Missing owners and deadlines should be marked unspecified; always check generated details.
6. Save useful preferences in **Personal memory**. They apply to future requests and can be deleted.

## What works

| Capability | v0.1 behaviour |
|---|---|
| Local agents | Everyday assistance, meeting minutes, document questions and planning via local Ollama |
| Workflows | Meeting → plan and documents → plan; each step's output is visible |
| Knowledge | Manual import and bounded keyword-ranked text excerpts; source titles attached |
| File access | Read-only indexing of selected folders; `.txt`, `.md`, `.csv`, `.json`, `.ics`, `.log` |
| Personal learning | Explicit saved preferences, searchable reference documents and saved outputs; no model fine-tuning or automatic observation |
| Meetings | Yogurt export import on Windows/Mac; recording remains in Yogurt |
| Outlook online | Optional device-code sign-in; import calendar events and inbox previews using Microsoft Graph |
| Exports | Download generated results as Markdown |

**Limits:** no PDF/DOCX parsing, OCR, full-disk indexing, semantic embeddings, web search, shell execution, desktop control or email sending. Knowledge retrieval selects up to four matching excerpts rather than reading every document. Agents are specialist prompts using the same selected model. Workflows are user-triggered sequences, not a scheduler. File changes require reindexing; imports are snapshots. Limit: 1,000 candidate text files per index, 200 KB per file. Use small focused folders.

## Outlook setup

Outlook is optional. Local AI does not require a Microsoft account.

1. In [Microsoft Entra app registrations](https://entra.microsoft.com/), create an application for your account audience. Use **accounts in any organizational directory and personal Microsoft accounts** if you want both Outlook.com and work/school support.
2. Under Authentication, enable **Allow public client flows**. This uses the device code flow; no client secret is needed.
3. Add delegated Microsoft Graph permissions **Mail.Read** and **Calendars.Read**. Your organization may require admin consent or block device-code sign-in.
4. Paste the application's client ID into Pybe Connections and choose **Connect Outlook**. Visit Microsoft's verification page shown in the sign-in message and enter the code. Pybe polls until sign-in completes or expires.
5. Choose **Import calendar & inbox**. It imports up to 50 events over the next seven days and the latest 20 inbox message previews. No full messages or attachments are fetched.

Tokens stay in process memory and disappear on disconnect/restart. No refresh tokens are requested; sign in again after expiry. Imported data remains in Knowledge until deleted, including after disconnect. Reimports update matching IDs; older, moved or deleted Outlook items are not automatically removed. Multiple-account separation is not implemented: delete old imported documents before switching accounts.

## Storage and privacy

The app listens only on `127.0.0.1:8765`. A random per-launch token protects API calls, with Host/Origin checks. Open the full private URL printed in the terminal; it is stored in that browser tab's session storage. Do not share it or expose this service through a tunnel or public proxy.

Configuration and SQLite data live in `~/.pybe` (Windows: `%USERPROFILE%\.pybe`). Set `PYBE_HOME` to change the location. Documents, preferences and runs are stored locally in plain text; OS account and disk security protect them. Back up this directory if needed. Source folder files are never modified. Deleting a document removes its indexed copy; it can return on the next index if its folder is still connected. Removing a folder deletes its indexed documents immediately. Deleting preferences or documents does not remove text already present in saved runs: delete those runs separately. SQLite deletion is logical, not secure erasure.

AI requests go only to `127.0.0.1:11434`; there is no cloud AI fallback. Outlook requests occur only when you connect/import. Installation and model downloads use the internet. No telemetry, remote fonts or CDN scripts. Untrusted documents are treated as reference material, and the model has no executable tools.

## Architecture and roadmap

See [the installation and assistant flow](docs/FLOW.md). Pybe orchestrates components rather than bundling or rebranding them. Ollama and Yogurt have their own licenses and model downloads.

Next milestones: native Yogurt MCP connector, optional local speech input, additional file parsers, configurable workflows, reviewed desktop actions and a signed desktop installer. These are plans, not current features.

## Validation

```bash
python3 -m unittest discover -s tests -v
```

CI runs the tests on Windows, macOS and Ubuntu with Python 3.9 and 3.12. Tests mock model calls; run the app against your downloaded model for an inference check. Native installer and Outlook authentication validation depend on an actual Windows/Mac environment and Microsoft account respectively.

## Upstream references

- [Ollama chat API](https://docs.ollama.com/api/chat)
- [Yogurt: downloads, exports and local meeting processing](https://github.com/FrigadeHQ/yogurt)
- [Microsoft device authorization flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-device-code)

MIT license. Contributions welcome.

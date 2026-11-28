# Pybe personal-assistant flow

```mermaid
flowchart TD
    A[One GitHub installation command] --> B{Windows or macOS}
    B --> C[Check Python and download Pybe]
    C --> D[Start Ollama and download a local model]
    D --> E[Open private loopback dashboard]
    E --> F[Save preferences explicitly]
    E --> G[Select and index project folders]
    E --> H[Yogurt: record and transcribe locally]
    H --> I[Export Markdown and import into Pybe]
    E --> J[Optional Outlook sign-in]
    J --> K[Import read-only calendar and inbox context]
    F --> L[Local context retrieval]
    G --> L
    I --> L
    K --> L
    L --> M{Choose agent or workflow}
    M --> N[Meeting agent]
    M --> O[Document agent]
    M --> P[Everyday assistant]
    N --> Q[Planning agent]
    O --> Q
    P --> R[Review and save output]
    Q --> R
```

The request, reference excerpts and explicit preferences go to Ollama on this PC. No autonomous tool execution is available. Outputs become saved runs, not automatically learned facts. To teach the assistant a preference, save it in Personal memory. To make a generated document searchable, import its Markdown export into Knowledge.

## Component boundaries

- **Pybe:** interface, configuration, SQLite knowledge/preferences, retrieval, workflow sequencing and optional Outlook import.
- **Ollama:** downloaded open-weight model and local inference. Hardware and model license determine suitability.
- **Yogurt:** independent recording/transcription app. This release integrates through text exports. Its optional MCP server is not connected yet.
- **Microsoft Graph:** authenticated internet connection for selected Outlook imports. No mail/calendar writes.

## Windows / Mac installation stages

| Stage | Windows | macOS |
|---|---|---|
| Prerequisite | Python 3.9+ with `py` launcher | Python 3.9+ as `python3` |
| Bootstrap | PowerShell downloads repository ZIP | Bash downloads repository ZIP |
| Inference | Installed Ollama; start `ollama serve` if needed | Installed Ollama app; launch and wait for API |
| Model | `ollama pull qwen3:0.6b` | `ollama pull qwen3:0.6b` |
| Assistant | `scripts/launch-windows.cmd` | `scripts/launch-mac.command` |
| Meetings | Separate Yogurt installer and model setup | Separate Yogurt installer and model setup |
| Optional online | Microsoft public-client app + user sign-in | Microsoft public-client app + user sign-in |

Installing Pybe does not grant whole-computer access. Choose specific source folders. To stop, close the running process. To uninstall, remove the Pybe installation folder; remove `~/.pybe` separately only if you intend to erase saved data. Ollama, its models and Yogurt remain independent.

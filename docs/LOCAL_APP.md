# HUMANWRITE Local — installation and use

HUMANWRITE Local 0.1.0 is a browser interface running on your own computer. It sends the complete, pinned Public Beta protocol and user-supplied draft to a **downloaded local Ollama model**. It does not use a hosted HUMANWRITE service, API key, detector or cloud model.

## 1. Install the prerequisites

- [Python](https://www.python.org/downloads/) 3.9 or later. On Windows, use the Python installer or an existing Python installation.
- [Ollama](https://ollama.com/download), installed using its instructions for Windows, macOS or Linux.
- Download the HUMANWRITE repository using GitHub's **Code → Download ZIP** and extract it, or clone it with Git.

No Node.js, pip install, database, API account or API key is needed.

## 2. Set Ollama to local-only mode

For strict local-only operation, disable Ollama's cloud features before working with documents. Ollama documents two options:

- In the existing `~/.ollama/server.json` file (on Windows, the equivalent is `%USERPROFILE%\.ollama\server.json`), add the JSON property `"disable_ollama_cloud": true`. Preserve any existing configuration properties. If creating a new file, its content can be `{"disable_ollama_cloud": true}`.
- Alternatively, set `OLLAMA_NO_CLOUD=1` in the environment of the process that starts the Ollama server.

Restart Ollama. Confirm its logs indicate that cloud mode is disabled. See the [official local-only instructions](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features). The HUMANWRITE checkbox records your confirmation; the app cannot independently prove how a separately running Ollama server is configured.

Start the Ollama app on Windows or macOS, or start the service on Linux. If no Ollama server is running, open a terminal and run `ollama serve`. Do not launch a second instance if the port is already in use.

## 3. Download a model

Use a downloaded, text-capable GGUF model. If you already have one installed, try it first. For a smaller starting model:

```sh
ollama pull llama3.2:3b
ollama list
```

The model download requires internet access and disk space. The HUMANWRITE application itself uses only local connections. A small model may be slow or fail the full protocol's constraints; model size alone does not ensure good output. A model with a larger supported context and enough RAM/VRAM may perform better. The app requests at least 32,768 context tokens to accommodate the full protocol, which increases memory use. See [Ollama context-length guidance](https://docs.ollama.com/context-length). If the model has less capacity, the app refuses when it can detect that from metadata. No context estimate guarantees that an entire prompt was attended to.

## 4. Start HUMANWRITE

Open a terminal in the extracted/cloned folder containing `app.py`.

**Windows (PowerShell):**

```powershell
py app.py
```

If `py` is unavailable, use `python app.py`.

**macOS / Linux:**

```sh
python3 app.py
```

Open **http://127.0.0.1:8765** in a browser. Keep the terminal open. Press Ctrl+C to stop the app. If port 8765 is occupied, start with `python app.py --port 8770` (or `py` / `python3`), then open the printed URL.

## 5. Edit a draft

1. Refresh the installed model list if needed.
2. Confirm that Ollama cloud functions are disabled.
3. Choose a mode and scope; paste your own draft.
4. Add source passages and writing constraints if relevant. No web retrieval is built in.
5. Click **Refine draft** (or **Audit draft**). Initial model loading and large contexts may take several minutes.
6. Review the draft and separately returned editorial note. Copy or save the text when satisfied.

Audit mode must not rewrite. A model-reported verification hold must keep the original text unchanged. Invalid, truncated or inconsistent model replies return an error; they are not presented as a successful edit.

## Privacy and security

- The app binds only to `127.0.0.1`. The Ollama endpoint is fixed to `127.0.0.1:11434`; no arbitrary remote URL, redirect, external proxy, external API or tools are used. It filters the model inventory to positive-size local GGUF records and rejects known cloud/remote indicators.
- Requests must originate from the local app; cross-origin and incorrect-host requests are refused, and POST requests require a custom header and JSON content.
- It does not store drafts, sources, outputs, history or telemetry, and makes no network call apart from the local Ollama HTTP API. Text exists in the browser's current session and in process memory. A user may explicitly save the draft to a local file.
- Model selection and user confirmation are defence-in-depth, not proof that the Ollama daemon is configured correctly. Disable cloud functions independently and do not expose the app or Ollama ports to the network. The app does not provide multi-user authentication.
- The model and Ollama are separate software; they may have their own licences, configurations and logs.
- The pinned protocol file is hash-checked at runtime; missing or modified versions cause the app to refuse editing. The app does not silently substitute a summary or alter the private authoritative 4.0 protocol.

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| Ollama offline | Open the Ollama app or run `ollama serve`; refresh. |
| No local models | Run `ollama list`; download a supported text model. Cloud and metadata-only entries are excluded. |
| Memory pressure, slow results | Use a smaller downloaded model or shorter text; close other memory-intensive apps. Check `ollama ps`. Do not reduce context below the app's minimum while using the full protocol. |
| Context budget exceeded | Shorten the draft or source excerpts; use 65,536 tokens only if the installed model and hardware support it. |
| Invalid model output | Try a shorter passage or more capable model supporting structured JSON output. Update Ollama. |
| Protocol missing or modified | Restore `HUMANWRITE.md` from this release. |
| Browser cannot connect | Keep the Python terminal running and open its printed loopback URL. |

## Testing status

The Python suite exercises the app with a synthetic, local mock Ollama server and the independent literal validator. It checks the complete prompt, model filtering, context constraints, invalid/partial outputs, hold and audit invariants and local request restrictions. Run:

```sh
python -m unittest discover -s tests -v
```

The optional Node.js test `node tests/test_frontend.cjs` exercises the frontend logic against synthetic DOM and fetch objects; it is not a real browser test. Node.js is not required to run the app.

The real model is not included in the repository. Actual Ollama inference quality, adherence to every editorial rule, model-specific runtime performance and a complete browser visual inspection remain to be verified on a user machine. The app is experimental and does not establish independent semantic preservation or human authorship. The historical RC2 evaluation is not a benchmark of the Ollama app.

API references: [chat](https://docs.ollama.com/api/chat), [model list](https://docs.ollama.com/api/tags), [structured outputs](https://docs.ollama.com/capabilities/structured-outputs), [local FAQ](https://docs.ollama.com/faq).

# HUMANWRITE 5.0 — Public Beta

HUMANWRITE is an experimental, prompt-based writing and editing protocol for improving natural expression, clarity and readability while preserving the author's meaning, facts, evidence and voice.

**Release status: 5.0.0-beta.1. Not a stable release.** The preceding RC2 failed the unconditional release criteria. Two targeted safeguards were added in this public adaptation; they have not received fresh independent comparative validation.

## Local web app — Ollama (new)

Run the HUMANWRITE writing workspace on your own computer with a downloaded local model. No API key or paid hosted AI service is needed. The app offers side-by-side editing, six modes, editing scope, optional source context, separate model-generated notes, and copy/save controls. It does not store drafts or provide detector scores.

**Start here:** [Local app setup for Windows, macOS and Linux](docs/LOCAL_APP.md).

After installing Python and Ollama, disabling Ollama cloud functions, downloading a local model, and downloading/extracting this repository, open a terminal in the project folder:

```bash
python app.py
```

(On Windows, `py app.py` also works; on macOS/Linux, use `python3 app.py` if needed.) Open **http://127.0.0.1:8765** in your browser. Select a downloaded local model and confirm local-only mode before editing.

App version: **0.1.0 experimental**. The exact 5.0.0-beta.1 protocol is hash-checked and sent in full. The local app requires a capable model and enough memory for a large context. The included test suite uses a fake Ollama service; real local model inference and writing quality have not yet been independently validated.

## Prompt-only quick start (no installation required)

1. Open [HUMANWRITE.md](HUMANWRITE.md), copy its complete contents or upload the file to your preferred AI assistant as context.
2. In the same conversation, provide your own text, intended audience, source material and permitted scope. For example:

   ```text
   Apply the supplied HUMANWRITE 5.0 Public Beta protocol.
   Mode: PROFESSIONAL. Edit only for clarity, grammar and natural flow.
   Preserve facts, figures, quotations and authorial intent.
   Do not invent evidence or introduce commitments.
   Separate material corrections and any verification limitations.
   Text: [paste the draft here]
   Sources: [provide relevant evidence if available]
   ```

3. Review the result against your original, especially claims, citations, figures and decisions. The model may make mistakes or not follow every instruction. Keep any required disclosures.

## Modes

| Mode | Intended use |
| --- | --- |
| GENERAL | Everyday writing and light editing |
| ACADEMIC | Permitted editing of academic drafts |
| RESEARCH | Source-sensitive scientific and technical prose |
| PROFESSIONAL | Workplace communication and business documents |
| SCRIPT | Spoken presentations, speeches and dialogue |
| AUDIT | Diagnose issues and suggest corrections without rewriting |

The `/HUMANWRITE` shorthand works only when the model has the complete protocol in context. It does not install a feature in ChatGPT or another assistant. For prompt-only use, users need access to an AI assistant for rewriting. For the included local web app, users need Ollama and a compatible downloaded model; no model weights or hosted inference service are included.

## Optional local validator

Python 3.9+; standard library only. No API key, network connection or installation required for the validator itself.

```bash
git clone https://github.com/stonemagar/HUMANWRITE.git
cd HUMANWRITE
python tools/validate.py examples/contract.json examples/output.txt
python -m unittest discover -s tests -v
```

On macOS/Linux, use `python3` if necessary. The checker verifies declared literal constraints, word-count bounds and exact unchanged text. It is a mechanical aid, not a semantic assessor or an automated rewriter. It can't tell whether a figure applies to the correct entity, whether a citation supports a claim, or whether a draft is human-authored. Read [validator guide](docs/VALIDATOR.md).

## Evidence and limitations

- [Historical benchmark results and release gates](docs/BENCHMARK.md)
- [Research and repository provenance](docs/PROVENANCE.md)
- [Changelog](CHANGELOG.md)

The last frozen comparative evaluation assessed 24 inputs × three versions. RC2: 21 passes, one material failure, two appropriate verification holds and no ambiguity verdicts; two editorial notes were not fully accurate. The common failure involved an unauthorised new decision. Results do not establish general superiority. These are historical RC2 results, **not** scores for this modified public beta. The evaluation corpus and raw private reviewer evidence are not distributed; the example and software tests are new and runnable.

HUMANWRITE is intended for transparent, legitimate writing support. It does not certify human authorship, promise detector scores, insert mistakes for concealment or replace original research. Follow publication, institutional and professional requirements, including disclosure of AI assistance. Never upload confidential information to a service without permission.

## Feedback

Report issues with a minimal, anonymised input, your editing permissions, expected behaviour, observed output, model/version if known and the check ID where applicable. Do not include confidential records or personal data. Please distinguish a tested defect from a stylistic preference.

## Licence

Original project materials and the local checker are released under the [MIT Licence](LICENSE). Third-party works remain under their respective terms; linked research is not relicensed.

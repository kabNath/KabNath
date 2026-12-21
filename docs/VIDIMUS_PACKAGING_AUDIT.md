# Vidimus packaging audit — PyPI name collision

**Date:** 21 December 2026. **Repository audited:** `kabNath/vidimus` at `41e45d5`.
**Status:** fix prepared on the branch `fix/pypi-distribution-name`, built and installed in
a clean virtual environment. **Nothing published to PyPI. `vidimus-audit` does not exist on
PyPI and must not be described as published.**

**Paused, 21 December 2026.** Vidimus and Spec Conformance Agent are being taken further —
architecture, performance, independent evaluation — before either is released. Until that
work resumes:

- Pull requests `vidimus#3`, `vidimus#4` and `spec-conformance-agentic#5` stay open and
  unmerged.
- No release is tagged and nothing is published to PyPI or TestPyPI.
- Every branch, fix and test already made is kept. Nothing is deleted or rebased.

What is verified and waiting, so it does not have to be redone: the rename to
`vidimus-audit` with `import vidimus` and the `vidimus` command unchanged; the `0.1.0a4`
version bump; wheel and sdist that build, install in fresh virtual environments and pass
`twine check`; 199 tests passing with the optional SDKs present; the dependency-resolution
fix in `resolve-vidimus-ref.sh`; and a Trusted Publishing workflow that carries no secret.
The name `vidimus-audit` was free on PyPI when last checked (21 December 2026) and should be
re-checked before any release.

---

## 1. The problem

`kabNath/vidimus` declares `name = "vidimus"` in `pyproject.toml` and documents
`pip install vidimus`. That name on PyPI belongs to someone else:

| | This project | The PyPI holder |
|---|---|---|
| Distribution | `vidimus` (unpublished) | `vidimus` 0.0.1 → 0.1.2 |
| Author | Wendenda Nathanael Kaboré | The Axiom Foundation |
| Repository | `github.com/kabNath/vidimus` | `github.com/TheAxiomFoundation/vidimus` |
| Summary | trust layer for agentic AI | verifiable custody of agent-produced records |

The descriptions are close enough that a reader who runs the documented command will not
immediately notice they installed the wrong package — the worst kind of collision. The
holder's own README calls it a "pre-release extraction target — nothing here verifies
anything yet", so the two will stay confusable as it grows.

## 2. Blast radius

Every documented install path was traced. **Sixteen files** referenced the name.

| Surface | Affected | Detail |
|---|---|---|
| `pyproject.toml` | yes | `name`, and the self-referential `all` extra |
| README, `ARCHITECTURE.md`, `docs/quickstart.md` | yes | the quick-start command and the `[onchain]` extra |
| In-code install hints | yes | `judges.py` (7), `otlp.py` (3), `anchor.py` (2), `duckdb_store.py` (2), `config.py`, `cli/main.py` |
| `examples/*.py` | yes | three docstring install lines |
| `.github/ISSUE_TEMPLATE/bug_report.md` | yes | the "install method" prompt |
| `tests/test_packaging.py` | yes | docstring only; the assertions are name-independent |
| Dockerfile | **no** | builds a wheel from the local source tree and installs that wheel |
| CI (`ci.yml`) | **no** | no publish step exists; nothing is pushed to PyPI today |
| **`spec-conformance-agentic`** | **no** | consumes Vidimus from a sibling source checkout (`../vidimus-main/.venv/bin/vidimus`) and its own `vidimus-svc/` sidecar, never from PyPI |

That last line is the important one: **the collision has not corrupted anything downstream.**
The only people affected are readers of the Vidimus README.

## 3. The new name

Candidates were checked against both the PyPI JSON API and the PEP 503 simple index, which
catches reserved and yanked names that the JSON API hides. All nine were free:

`vidimus-audit` · `vidimus-ai` · `vidimus-trust` · `vidimus-attest` · `vidimus-core` ·
`vidimus-toolkit` · `vidimusai` · `pyvidimus` · `vidimus-llm`

**Chosen: `vidimus-audit`.**

- It matches the identity the project already uses elsewhere (`vidimus.audit`).
- It says what the package does, which `-core`, `-ai` and `-toolkit` do not.
- It keeps the brand first, so the PyPI page still reads as Vidimus.
- `pyvidimus` and `vidimusai` both look like a squatter working around a taken name.

## 4. What changed, and what deliberately did not

**Changed** — only the distribution name and the strings that tell someone how to install it:

```diff
- name = "vidimus"
+ name = "vidimus-audit"
- all = ["vidimus[duckdb,otel,onchain,openai,anthropic,ollama,rag]"]
+ all = ["vidimus-audit[duckdb,otel,onchain,openai,anthropic,ollama,rag]"]
```

…plus every `pip install vidimus…` string across the sixteen files, a note in the README
saying which name to install and why, and a `CHANGELOG` entry under *Unreleased*.

**Unchanged, on purpose:**

| Thing | Still |
|---|---|
| Import package | `import vidimus` |
| Console script | `vidimus …` |
| Source layout | `src/vidimus/` |
| Repository name | `kabNath/vidimus` |
| Environment variables | `$VIDIMUS_HOME`, `VIDIMUS_STORE`, … |
| Existing trace stores | load unchanged |

A distribution name and an import name are different things, and keeping the import stable
means no existing code or document breaks. Renaming the repository would break every link
in this profile and in `spec-conformance-agentic` for no gain.

## 5. Verification performed

Built with hatchling and installed into a clean virtual environment from the built wheel —
not from the source tree — so the metadata is the one PyPI would serve.

| Check | Result |
|---|---|
| `python -m build` | `vidimus_audit-0.1.0a3-py3-none-any.whl` and `.tar.gz` |
| `pip install <wheel>` in a clean venv | succeeds |
| `pip show vidimus-audit` | `Name: vidimus-audit`, `Version: 0.1.0a3` |
| `import vidimus` | works, package name unchanged |
| `vidimus version` | prints `vidimus 0.1.0a3` |
| Extras in the installed metadata | all nine: `all`, `anthropic`, `dev`, `duckdb`, `ollama`, `onchain`, `openai`, `otel`, `rag` |
| Core dependencies | `click`, `cryptography`, `duckdb`, `numpy`, `pydantic`, `rich` — unchanged |
| `vidimus-audit[all]` resolution | resolves to 98 packages including `web3`, `sentence-transformers`, `openai`; hatchling flattened the self-referential extra correctly |
| `pytest tests/test_packaging.py` | 2 passed against the installed build |
| Residual `pip install vidimus` strings | none |

## 6. What is left for you

1. Review the branch `fix/pypi-distribution-name` and merge it when you are satisfied.
2. Decide whether to publish. Nothing has been uploaded, and no release workflow exists in
   this repository yet — publishing is currently a manual `twine upload`.
3. If you do publish, consider claiming `vidimus-audit` early even at `0.1.0a3`, so the
   second name cannot go the way of the first.
4. Optional: open a courteous issue on `TheAxiomFoundation/vidimus` noting the overlap. They
   hold the name legitimately and there is nothing to dispute, but it is worth both projects
   knowing the other exists.

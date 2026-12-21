# GitHub profile recommendations

Everything here is outside the profile README and has to be applied by hand in GitHub's own
settings. Each item is ready to paste. Verified against the live GitHub API on
21 December 2026.

---

## 1. Profile bio

The bio field is capped at 160 characters and is the first thing a recruiter reads under
your avatar. It is currently **empty**.

> AI Engineer & Researcher — LLM & agentic systems, GPU computing, AI-native wireless. PhD candidate at NTUT. 10 peer-reviewed papers, 5 live browser demos.

152 characters.

Shorter alternative if you prefer it to breathe:

> AI Engineer & Researcher. LLM & agentic systems · GPU computing · AI-native wireless. PhD candidate at NTUT, Taipei.

Also set, in the same settings panel:

| Field | Value |
|---|---|
| Company | *leave empty* — a university is not an employer, and "NTUT" reads as one |
| Location | `Taipei, Taiwan` *(already set)* |
| Website | `https://huggingface.co/Nathan226` — it is the single link with the most working artefacts behind it |
| Social links | LinkedIn, ORCID, Hugging Face |

---

## 2. Repository descriptions

The description is what a recruiter sees in search results and on your repository list,
without the README. Seven are already good and are left alone; four are worth changing.

| Repository | Action | Proposed description |
|---|---|---|
| `boussole-assistant-ventes` | **change** | End-to-end local-first BI copilot: text-to-SQL and agentic LoRA fine-tuning, hybrid RAG, numeric verification, evaluation and MLOps. Browser demo. |
| `vidimus` | **change** | Tamper-evident traces, calibrated evaluation metrics and offline-verifiable Ed25519 attestations for LLM and agent pipelines. |
| `spec-conformance-agentic` | keep | *(current description is accurate and specific)* |
| `gpu-accelerated-ai-ran-phy-lab` | keep | *(current)* |
| `cuda-phy-channel-estimation` | keep | *(current)* |
| `sionna-link-adaptation-drl` | **change** | Deep RL for 5G/6G link adaptation: PPO against a tuned OLLA baseline over the 28-index 3GPP MCS table, with a Sionna integration path. |
| `federated-csi-feedback` | **change** | Federated learning for CSI feedback compression: CsiNet + FedAvg under non-IID channels, ONNX browser inference, and a tuned centralised-vs-federated comparison. |
| `Camoe` | keep | *(current)* |
| `frix-project` | keep | *(current)* |
| `Market-regime-engine` | **change** | Regime detection, risk allocation and live health monitoring for systematic trading: six-indicator classifier, crisis gates, drawdown kill-switch, unit-tested walk-forward. |
| `AI-Capital` | **change** | Systematic cross-asset momentum strategy on QuantConnect/LEAN: regime detection, inverse-volatility sizing, crisis kill-switch. Backtest plus live paper trading. |

The current `vidimus` description contains `Rag` as a word, which reads as a typo for RAG
and undersells the project; that alone is worth the edit.

---

## 3. Repository topics

Topics drive GitHub search and the "Explore" surfaces. **Two repositories have none at
all** — those are the urgent ones.

| Repository | Now | Add |
|---|---|---|
| `cuda-phy-channel-estimation` | **0 topics** | `cuda` `gpu` `cuda-kernels` `cublas` `nsight` `high-performance-computing` `channel-estimation` `mmse` `ofdm` `wireless-communication` |
| `sionna-link-adaptation-drl` | **0 topics** | `reinforcement-learning` `ppo` `deep-learning` `pytorch` `5g` `6g` `link-adaptation` `sionna` `wireless-communication` `gymnasium` |
| `spec-conformance-agentic` | 5 | add `llm` `typescript` `mcp` `conformance` `o-ran` |
| `Market-regime-engine` | 6 | add `regime-detection` `risk-parity` `walk-forward` |
| `AI-Capital` | 6 | add `asset-allocation` `lean` `backtesting` |
| `frix-project` | 6 | add `deep-reinforcement-learning` `order-execution` `llm` |
| `vidimus` | 14 | leave as is — already at a sensible ceiling |
| others | 9–13 | leave as is |

Keep topics lowercase and hyphenated; GitHub normalises them anyway, and the ones above are
all existing topics with real traffic rather than invented tags.

---

## 4. Pinned repositories

Six is GitHub's limit. Pins are drag-reorderable, and the order below is deliberate: it
walks a reader from applied LLM systems to research depth.

| # | Repository | Why it earns the slot |
|---|---|---|
| 1 | `boussole-assistant-ventes` | The widest surface: fine-tuning, agents, RAG, evaluation, serving, MLOps — and a demo that runs a real model in the browser. |
| 2 | `spec-conformance-agentic` | The most senior engineering on display: a bounded agent with deterministic guards on a full production stack. |
| 3 | `vidimus` | Shows the evaluation discipline the other repositories rely on, and reads as a genuine point of view. |
| 4 | `gpu-accelerated-ai-ran-phy-lab` | CUDA plus standards-based simulation, published as a package, with a withdrawn result written up rather than hidden. |
| 5 | `Camoe` | A pre-registered 60-seed experiment. Rare on GitHub, and immediately legible to a research engineer. |
| 6 | `frix-project` | A clean negative result under an honest cost model. |

**For a telecom, 6G or RAN application**, swap slot 6 for `federated-csi-feedback`: it pairs
federated learning with the AI-RAN lab and keeps the wireless story continuous.

**For a pure LLM or agent application**, swap slot 4 for `cuda-phy-channel-estimation` only
if the role is GPU-adjacent; otherwise keep the lab, since it is the clearest evidence that
you work below the framework layer.

Pins are set from the profile page: **Customize your pins**, then drag to order.

---

## 5. Order of presentation in the README

The README already follows this and it should stay this way:

1. **LLM, Agentic AI & AI Assurance** — the roles you are targeting read this first, and it
   is where the strongest systems work is.
2. **GPU Computing & AI-Native Wireless** — depth and the research connection.
3. **Quantitative ML & Decision Systems** — a serious application domain, deliberately
   third so markets do not read as half your identity.

Within each section the section-leading project is the full-width card. That is the one a
skimming reader sees, so it should always be the strongest in its group.

---

## 6. Technical skills presentation

Keep skills attached to evidence rather than listed. The README does this in two places and
neither should become a wall:

- The **What I build** block, four short paragraphs — models, agents, systems, evidence —
  each naming only tools that appear in a linked repository.
- The **per-card badges**, four to seven per project, naming the techniques that project
  actually demonstrates.

What to keep out, and why: skill-percentage bars (unverifiable), language pie charts
(measures lines of code, not ability), `github-readme-stats` panels and streak counters
(third-party uptime dependency, no evidential value), contribution snakes, and flag emoji
standing in for languages.

---

## 7. Links

| Where | Value |
|---|---|
| Profile website field | `https://huggingface.co/Nathan226` |
| Profile social links | LinkedIn · ORCID · Hugging Face |
| README header | Hugging Face · ORCID · LinkedIn, then the five live demos |
| README footer | LinkedIn · ORCID · Hugging Face · email |

The five Spaces are the strongest link set you own: they are the only place a recruiter can
*use* the work in ten seconds without installing anything. They belong above the fold, which
is where the README now puts them.

---

## 8. Research and publications section

Already implemented in the README: five named papers with resolving DOIs, then the ORCID
link for the full ten. Two things to keep doing:

- **Name the venue, not a count.** "10 peer-reviewed publications, eight IEEE" is a summary;
  the DOIs are the evidence. A bare counter is not checkable.
- **Keep ORCID current.** It is the one source this profile treats as authoritative for the
  publication list, and the DOI links were all resolved against IEEE Xplore on
  21 December 2026.

If the IEEE TAES manuscript is accepted, add it to ORCID first; the README table should be
updated from ORCID rather than the other way round.

---

## 9. Two things to fix outside this repository

1. **`vidimus` PyPI name.** The distribution name `vidimus` belongs to an unrelated project,
   so the documented `pip install vidimus` installs someone else's package. A fix is
   prepared on the branch `fix/pypi-distribution-name` in that repository — see
   [`VIDIMUS_PACKAGING_AUDIT.md`](VIDIMUS_PACKAGING_AUDIT.md). Paused on 21 December 2026
   and not merged: Vidimus and Spec Conformance Agent are being taken further before
   release. Until then the profile advertises no `pip install` for Vidimus, which is
   already the case, so nothing here is blocked by the pause.
2. **`AI-Capital` has no recognised licence.** GitHub reports `NOASSERTION`, which means no
   licence file it can identify. Either add a licence, or state in the README that the code
   is published for reading only. As it stands, nobody knows what they may do with it, and
   that is a small but real friction for a reviewer.

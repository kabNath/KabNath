<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/profile/hero-dark.webp">
  <source media="(prefers-color-scheme: light)" srcset="assets/profile/hero-light.webp">
  <img alt="Wendenda Nathanael Kaboré — AI Engineer and Researcher. An isometric diagram running left to right: datasets feeding a model, an agent routing to tools with a Merkle-tree attestation beneath it, and a GPU die feeding a stack of deployed services, over a faint lattice of wireless masts." src="assets/profile/hero-dark.webp" width="100%">
</picture>

</div>

# Wendenda Nathanael Kaboré

**AI Engineer & Researcher** — LLM & agentic systems · GPU computing · AI-native wireless

From research and model training to evaluation, deployment and observability.

[Hugging Face](https://huggingface.co/Nathan226) · [ORCID](https://orcid.org/0009-0006-8255-8711) · [LinkedIn](https://www.linkedin.com/in/wendenda-nathanael-kabore-87b7b3272/) · PhD candidate, National Taipei University of Technology · Taipei, Taiwan

**Five demos you can open in a browser, no install:** [Boussole SQL Explorer](https://huggingface.co/spaces/Nathan226/Boussole-Demo) · [OFDM channel estimation](https://huggingface.co/spaces/Nathan226/airan-ofdm-static) · [Federated CSI compression](https://huggingface.co/spaces/Nathan226/federated-csi-static) · [CAMoE routing](https://huggingface.co/spaces/Nathan226/camoe-static) · [FRIX execution cost](https://huggingface.co/spaces/Nathan226/frix-static)

---

## What I build

I build AI systems end to end and then try to break my own results. That means the whole
chain — synthetic data generation, LoRA fine-tuning and quantisation, retrieval and tool
use, bounded agent loops, CUDA kernels, containerised serving, metrics and traces — and,
where the result matters, an evaluation protocol fixed before the first seed runs. Several
of these repositories
publish a corrected or withdrawn result next to the original one, because a benchmark that
only ever confirms its author is not a benchmark.

My doctoral research is on AI-native wireless: multi-agent and federated deep reinforcement
learning for UAV-assisted, RIS-assisted and space–air–ground networks. The same toolkit —
sequential decisions under uncertainty,
careful measurement, hard safety limits — is what I apply to quantitative execution and
allocation problems. Every quantitative statement below is reconciled against its source in
[`docs/PROFILE_CLAIMS.md`](docs/PROFILE_CLAIMS.md).

---

## LLM, agentic AI & AI assurance

### [Boussole](https://github.com/kabNath/boussole-assistant-ventes) — local-first BI copilot

[![Boussole: a question enters a router that splits into a read-only SQL store and a hybrid retrieval index; both feed an evidence-validation gate that produces an answer with rows and citations, with two separate serving adapters below.](assets/profile/projects/boussole.webp)](https://github.com/kabNath/boussole-assistant-ventes)

Turns a sales question into inspectable SQL, retrieves the governing business policy, and
checks the numbers in its own prose against the rows it actually returned.

- Two adapters fine-tuned from Qwen2.5-1.5B — one for text-to-SQL, one agentic — with SFT,
  GRPO/RLVR and distillation experiments, and NF4, BF16 and GGUF export paths. The GGUF
  build runs **in the browser** over WebAssembly, with no hosted inference endpoint.
- Held-out evaluation, 139 cases: SQL task success **44/139 (31.65%)**, Wilson 95% 24.50–39.79; the agent reached a correct answer in **28/139 (20.14%)** episodes and
  exhausted its step budget in 92. The often-quoted **28/33 (84.85%)** is conditional on
  final answers that carried SQL with a reference query — it is not an overall rate, and
  reporting it as one would drop 106 episodes.
- Deployment evidence is one RTX 4090 under Docker plus a local **CPU** `kind` cluster,
  MLflow, a controlled Prometheus alert and real OTLP traces: functional checks, not
  production availability.

[Repository](https://github.com/kabNath/boussole-assistant-ventes) · [Final evaluation](https://github.com/kabNath/boussole-assistant-ventes/blob/master/results/2026-12-19-final/README.md) · [Live SQL demo](https://huggingface.co/spaces/Nathan226/Boussole-Demo) · [Models](https://huggingface.co/Nathan226/Boussole-SQL-1.5B) · [Dataset](https://huggingface.co/datasets/Nathan226/Boussole-Dataset)

### [Vidimus](https://github.com/kabNath/vidimus) — tamper-evident evaluation records

[![Vidimus: timestamped event chips on a baseline rise through a Merkle tree to a signed envelope, which an independent verifier checks across a dashed offline gap using a pinned trust key.](assets/profile/projects/vidimus.webp)](https://github.com/kabNath/vidimus)

An audit layer for agent and LLM pipelines: if a report says the hallucination rate was *X*,
you should be able to prove the traces behind it were not edited afterwards.

- Every interaction is hashed and chained into a Merkle tree; evaluation reports are signed
  with Ed25519 and verified **offline** against a pinned issuer key, including from a
  single-file browser verifier with no backend and no CDN.
- Metrics carry a bootstrap confidence interval and an inter-judge agreement score rather
  than a point estimate dressed as truth.
- It states its own limits, and so does this card: a signature proves **integrity, not
  identity**, it cannot show that the traces are complete or the judges correct, and the
  Merkle root is only recomputed when you pass the exported traces.

[Repository](https://github.com/kabNath/vidimus) · [Architecture](https://github.com/kabNath/vidimus/blob/main/ARCHITECTURE.md) · [Browser verifier](https://github.com/kabNath/vidimus/blob/main/verifier/index.html) · [Known limitations](https://github.com/kabNath/vidimus#known-limitations)

### [Spec Conformance Agent](https://github.com/kabNath/spec-conformance-agentic) — cited verdicts over 3GPP text

[![Spec Conformance Agent: a stack of specification documents feeds a clause cross-reference graph, which feeds a verdict matrix whose rows are colour-coded as committed, cited or routed to human review.](assets/profile/projects/spec-conformance-agent.webp)](https://github.com/kabNath/spec-conformance-agentic)

A first-pass conformance matrix over a 3GPP specification and a vendor's implementation
documents, where every verdict cites the clause that governs it.

- Retrieval is **vectorless clause-graph navigation** over Neo4j with a Qdrant fallback,
  inside a bounded LangGraph state machine. Deterministic guards run before any verdict
  commits: the supporting excerpt must appear verbatim in the ingested clause, and a `gap`
  also needs a verifier from a different model family to agree.
- On a 40-item gold set over a 266-clause TS 38.331 extract, two passes committed 22 and 23
  verdicts at **21/22 (95.5%)** and **22/23 (95.7%)** accuracy (Wilson 78–99 and 79–99),
  routing **45.0%** and **42.5%** of requirements to human review. Both passes score the
  same 40 items, and those items were visible while the guards were designed — small sample,
  not an independent evaluation.
- This is document-level review, not radio conformance certification, and the Terraform plus
  App Runner stack is infrastructure as code, not a service I am running.

[Repository](https://github.com/kabNath/spec-conformance-agentic) · [Evaluation and limits](https://github.com/kabNath/spec-conformance-agentic/blob/main/EVAL.md) · [MCP integration](https://github.com/kabNath/spec-conformance-agentic/blob/main/docs/INTEGRATION.md)

---

## GPU computing & AI-native wireless

### [GPU-Accelerated AI-RAN PHY Lab](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab) — one runnable PHY chain

[![GPU AI-RAN PHY Lab: a GPU package and die with lit compute tiles emits lanes of complex IQ data into an OFDM resource grid with a regular pilot pattern, which links out to three sector antenna masts.](assets/profile/projects/gpu-ai-ran-phy-lab.webp)](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab)

OFDM channel estimation from a CPU reference up to custom CUDA, a standards-based link
simulation, and link adaptation driven by the measured curves — in one installable package.

- CPU reference estimators, a CUDA MMSE implementation with cuSolver and cuBLAS, Sionna
  link-level simulation and link adaptation, held together by regression tests.
- The corrected CPU experiments report a **+2.4 to +3.9 dB** MMSE gain with linear pilot
  interpolation over the stated SNR sweep.
- The headline GPU speedup this project used to advertise is **withdrawn pending
  re-measurement**: two RTX 4090 records disagree by 5.3× at N=1024 and the original CPU
  baseline was inefficient. CI compiles the CUDA without a GPU, which validates nothing
  about performance. The discrepancy is written up rather than quietly dropped.

[Repository](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab) · [Benchmark discrepancy](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab/blob/main/results/BENCHMARK_DISCREPANCY.md) · [Technical guide](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab/blob/main/docs/TECHNICAL_GUIDE.md) · [Browser demo](https://huggingface.co/spaces/Nathan226/airan-ofdm-static) · [PyPI](https://pypi.org/project/airan-phy-lab/)

### [CUDA PHY Channel Estimation](https://github.com/kabNath/cuda-phy-channel-estimation)

<a href="https://github.com/kabNath/cuda-phy-channel-estimation"><img src="assets/profile/projects/cuda-phy-channel-estimation.webp" width="420" alt="Three matrix planes showing the optimisation path — scattered single-thread work, shared-memory tiles, then a fully covered vendor-library block — beside a stepped DRAM, L2 and SM memory hierarchy, with relative throughput standpipes."></a>

One operation — the batched complex GEMM at the heart of MMSE — taken down the
naive → shared-memory tiled → cuBLAS path, with the Nsight Compute commands to check the
explanation rather than take it on faith. cuBLAS reaches **2.50×** the naive kernel, and
only at the configuration measured (N=256, B=4096, complex64, RTX 4090, sm_89). Tiling buys
just 1.14×, and the write-up argues why: the working set already fits the 4090's L2, so
there is little DRAM traffic left to cut.

[Repository](https://github.com/kabNath/cuda-phy-channel-estimation) · [Profiling method](https://github.com/kabNath/cuda-phy-channel-estimation/blob/main/profiling/nsight.md)

### [Sionna Link Adaptation DRL](https://github.com/kabNath/sionna-link-adaptation-drl)

<a href="https://github.com/kabNath/sionna-link-adaptation-drl"><img src="assets/profile/projects/sionna-link-adaptation-drl.webp" width="420" alt="A base-station mast transmits to a mobile terminal across a varying channel; ACK and NACK chips return along a dashed feedback path to a rising staircase of modulation-and-coding steps, beside a schematic error-rate curve."></a>

PPO against a tuned OLLA baseline over the 28-index 3GPP MCS table, under non-stationary
SNR with handover-style jumps. The honest read, from this repository's own table:
**OLLA leads at 5, 10, 15 and 20 dB**; PPO matches it only at 0 dB (126 ± 113 vs 128 ± 114
over 40 episodes per point) and clearly beats random throughout. What is interesting is
that it gets there from ACK/NACK feedback alone in about three minutes of CPU training. The
Sionna backend is an integration sketch, not the simulator behind these runs.

[Repository](https://github.com/kabNath/sionna-link-adaptation-drl)

### [Federated CSI Feedback](https://github.com/kabNath/federated-csi-feedback)

<a href="https://github.com/kabNath/federated-csi-feedback"><img src="assets/profile/projects/federated-csi-feedback.webp" width="420" alt="Four client terminals, each with its own local encoder and a visibly different channel signature, send updates along arcs converging on a central aggregation node, which broadcasts back and produces a reconstructed angular-delay CSI map."></a>

A CsiNet-style autoencoder for CSI compression trained with FedAvg across heterogeneous
synthetic channel scenarios, exported to ONNX so the encoder and decoder run in a browser.
In the fair comparison — both arms tuned on a separate validation split — **centralised
training led by 0.544 dB NMSE** (95% bootstrap CI [−0.720, −0.307]), over four evaluation
seeds, one tuning seed and a limited grid. That supersedes an earlier claim of parity,
which this repository retracted. The channels are synthetic, not a standardised 3GPP
simulator.

[Repository](https://github.com/kabNath/federated-csi-feedback) · [Fair comparison](https://github.com/kabNath/federated-csi-feedback/blob/main/results/FAIR_COMPARISON.md) · [Browser demo](https://huggingface.co/spaces/Nathan226/federated-csi-static)

### [CAMoE](https://github.com/kabNath/Camoe)

<a href="https://github.com/kabNath/Camoe"><img src="assets/profile/projects/camoe.webp" width="420" alt="A router reading a channel-quality gauge chooses between a nearby local fallback expert and, across a long wireless hop, a cluster of larger remote specialist experts reached by paths of differing weight."></a>

A mixture-of-experts router that uses wireless channel quality to decide between a local
fallback and remote specialists — a CPU-runnable proof of concept, not a deployed LLM. The
pre-registered 60-seed experiment gives **+3.699 accuracy points** over a matched decoy
(95% bootstrap CI [+2.163, +5.210]). The interval excludes zero, so the advantage is real;
its lower bound sits below the 3-point threshold fixed before the first seed, so an effect
below practical relevance stays compatible with the data. The cost contrast is inconclusive.

[Repository](https://github.com/kabNath/Camoe) · [Pre-registration](https://github.com/kabNath/Camoe/blob/main/PREREGISTRATION.md) · [Confirmatory result](https://github.com/kabNath/Camoe/blob/main/results/CONFIRMATORY_RESULT.md) · [Browser demo](https://huggingface.co/spaces/Nathan226/camoe-static)

---

## Quantitative ML & systematic decision systems

### [FRIX](https://github.com/kabNath/frix-project)

<a href="https://github.com/kabNath/frix-project"><img src="assets/profile/projects/frix.webp" width="420" alt="Two opposing staircases of order-book depth around a marked spread, an execution schedule of child orders along a horizon ribbon, and three policy lanes feeding a stacked cost-attribution block."></a>

An execution simulator with queue contention, fees, partial fills and adverse selection,
used as a benchmark for classical schedules against PPO/SAC and an LLM meta-controller on
crypto limit-order-book data. **No learned policy beat the selected classical reference** on
mean implementation shortfall over the reported BTC and ETH windows; the LLM was tested on
BTC only. The repository marks those real-data estimates and their significance tests
**provisional**, because the reference was chosen on the test set and has not been
recomputed under the corrected protocol. A negative result, published together with the
reason it is not yet final.

[Repository](https://github.com/kabNath/frix-project) · [Benchmark spec](https://github.com/kabNath/frix-project/blob/main/docs/FRIX_execution_benchmark_spec.md) · [Browser demo](https://huggingface.co/spaces/Nathan226/frix-static)

### [Market Regime Engine](https://github.com/kabNath/Market-regime-engine)

<a href="https://github.com/kabNath/Market-regime-engine"><img src="assets/profile/projects/market-regime-engine.webp" width="420" alt="Six indicator columns feed a classifier that emits four regime tiles at different elevations — bull, neutral, bear and crisis — into a slatted risk gate topped by a kill-switch, with bounded exposure leaving it."></a>

The layer that sits around a trading signal rather than the signal itself: what regime are
we in, how much risk do we take, and is it still safe to trade at all. A six-indicator
BULL/NEUTRAL/BEAR/CRISIS classifier with hard crisis gates that override the score,
inverse-volatility sizing with a volatility target and a gross cap, and a monitoring battery
with a trailing-drawdown kill-switch. The walk-forward protocol is enforced by a unit test.
The published figures come from a deliberately simple demo strategy on synthetic tapes — a
sanitised extraction, not a live book's track record.

[Repository](https://github.com/kabNath/Market-regime-engine)

### [AI-Capital](https://github.com/kabNath/AI-Capital)

<a href="https://github.com/kabNath/AI-Capital"><img src="assets/profile/projects/ai-capital.webp" width="420" alt="Nine cross-asset tracks feed a scoring block; three selected assets rise out of the field into inverse-volatility weights, pass vol-target and hard-cap chevrons, and resolve into a single stacked allocation column."></a>

A systematic cross-asset momentum strategy on QuantConnect/LEAN with regime detection,
inverse-volatility sizing and a crisis kill-switch, public as a representative architecture
sample. The 2010–2026 figures — CAGR 12.46%, max drawdown −17.1%, Sharpe 0.633 — are a
**backtest**, and the repository treats backtests as hypotheses rather than proof. The
out-of-sample record is **paper trading** started in May 2026. No realised return and no
managed capital are claimed.

[Repository](https://github.com/kabNath/AI-Capital)

---

## Engineering capabilities

Grouped by what the repositories above actually demonstrate, each with somewhere to go and check.

| Capability | Tools in use | Where to see it |
|---|---|---|
| **LLM & model lifecycle** | LoRA/QLoRA SFT, GRPO/RLVR, distillation, NF4 · BF16 · GGUF quantisation, ONNX export, PyTorch | [Boussole](https://github.com/kabNath/boussole-assistant-ventes), [CAMoE](https://github.com/kabNath/Camoe), [Federated CSI](https://github.com/kabNath/federated-csi-feedback) |
| **Agent orchestration & retrieval** | Bounded LangGraph state machines, tool use, clause-graph navigation over Neo4j, hybrid and vector retrieval, verbatim-citation guards, abstention and human routing, MCP | [Spec Conformance Agent](https://github.com/kabNath/spec-conformance-agentic), [Boussole](https://github.com/kabNath/boussole-assistant-ventes) |
| **Evaluation & AI assurance** | Held-out protocols, Wilson and bootstrap intervals, pre-registration and matched controls, multi-seed designs, Merkle-chained traces, Ed25519 attestation | [Vidimus](https://github.com/kabNath/vidimus), [CAMoE](https://github.com/kabNath/Camoe), [Boussole](https://github.com/kabNath/boussole-assistant-ventes), [FRIX](https://github.com/kabNath/frix-project) |
| **GPU & scientific computing** | CUDA C++, cuBLAS/cuSolver, Nsight Compute profiling, OFDM/MMSE PHY, NumPy/CuPy references, Sionna | [GPU AI-RAN PHY Lab](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab), [CUDA PHY](https://github.com/kabNath/cuda-phy-channel-estimation) |
| **Deployment & observability** | Docker and Compose, Helm and local Kubernetes, MLflow, Prometheus/Grafana, OpenTelemetry, Terraform, GitHub Actions, PyPI packaging | [Boussole](https://github.com/kabNath/boussole-assistant-ventes), [Spec Conformance Agent](https://github.com/kabNath/spec-conformance-agentic), [`airan-phy-lab`](https://pypi.org/project/airan-phy-lab/), [`federated-csi-feedback`](https://pypi.org/project/federated-csi-feedback/) |
| **Wireless & quantitative research** | Multi-agent and federated deep RL, RIS/UAV/SAGIN optimisation, link adaptation, CSI compression, market microstructure and execution benchmarking | [Publications](https://orcid.org/0009-0006-8255-8711), [FRIX](https://github.com/kabNath/frix-project) |

---

## Research

PhD candidate at **National Taipei University of Technology**, working on AI-native
wireless: multi-agent and federated deep reinforcement learning for UAV-assisted,
RIS-assisted and space–air–ground integrated networks. Ten peer-reviewed publications,
eight of them in IEEE venues. Member of the NVIDIA 6G Developer Program.

- *Joint Trajectory and RIS Phase Shift Design for RIS-Assisted SAGIN: A FL-MADRL Approach* — IEEE Open Journal of Vehicular Technology, 2026. [DOI](https://doi.org/10.1109/OJVT.2026.3668772)
- *Joint UAV 3D Trajectory and Resource Allocation for Integrated LEO Satellite and Multi-UAV-Enabled Marine IoT Networks* — IEEE Internet of Things Journal, 2025. [DOI](https://doi.org/10.1109/JIOT.2025.3598332)
- *Multi-Agent Deep Reinforcement Learning Based Optimizing Joint 3D Trajectories and Phase Shifts in RIS-Assisted UAV-Enabled Wireless Communications* — IEEE Open Journal of Vehicular Technology, 2024. [DOI](https://doi.org/10.1109/OJVT.2024.3486197)
- *Optimizing drone base station deployments and RIS phase-shifts in SAGIN systems through deep reinforcement learning* — IEEE VTC2025-Fall. [DOI](https://doi.org/10.1109/vtc2025-fall65116.2025.11310283)

[Full list on ORCID](https://orcid.org/0009-0006-8255-8711)

---

## Contact

[LinkedIn](https://www.linkedin.com/in/wendenda-nathanael-kabore-87b7b3272/) · [ORCID](https://orcid.org/0009-0006-8255-8711) · [Hugging Face](https://huggingface.co/Nathan226) · [Email](mailto:nooptanio2007@gmail.com) · Taipei, Taiwan

<sub>Artwork in this profile is original, generated by <a href="scripts/render_profile_assets.py">scripts/render_profile_assets.py</a>; no diagram here depicts a measured value. Every figure quoted above is reconciled with its source in <a href="docs/PROFILE_CLAIMS.md">docs/PROFILE_CLAIMS.md</a>.</sub>

<div align="center">

<picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/hero.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/hero-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/hero-anim.webp"><img src="assets/profile/hero-anim-light.webp" width="100%" alt="Wendenda Nathanael Kaboré — AI Engineer and Researcher. An isometric diagram running left to right: datasets feeding a model, an agent routing to tools with a Merkle-tree attestation beneath it, and a GPU die feeding a stack of deployed services, over a faint lattice of wireless masts."></picture>

</div>

# Wendenda Nathanael Kaboré

**AI Engineer & Researcher** — LLM & agentic systems · GPU computing · ML systems · AI-native wireless

I train, evaluate, optimise and ship AI systems end to end, and I publish the evidence that says how well they work.

[Hugging Face](https://huggingface.co/Nathan226) · [ORCID](https://orcid.org/0009-0006-8255-8711) · [LinkedIn](https://www.linkedin.com/in/wendenda-nathanael-kabore-87b7b3272/) · PhD candidate, National Taipei University of Technology · Taipei, Taiwan

**Run my work in your browser, nothing to install —** [text-to-SQL inference](https://huggingface.co/spaces/Nathan226/Boussole-Demo) · [OFDM channel estimation](https://huggingface.co/spaces/Nathan226/airan-ofdm-static) · [federated CSI compression](https://huggingface.co/spaces/Nathan226/federated-csi-static) · [channel-aware routing](https://huggingface.co/spaces/Nathan226/camoe-static) · [execution cost](https://huggingface.co/spaces/Nathan226/frix-static)

---

## What I build

**Models.** LoRA/QLoRA supervised fine-tuning, GRPO/RLVR and distil­la­tion experiments on Qwen2.5, NF4 · BF16 · GGUF quant­isa­tion, ONNX export, and WebAssembly inference that runs a 1.5B model client-side with no serving endpoint.

**Agents.** Bounded LangGraph state machines, tool use with step and query budgets, vectorless clause-graph retrieval over Neo4j, hybrid dense/sparse RAG, determ­in­istic citation guards, abstention and human-review routing.

**Systems.** CUDA C++ kernels with cuSolver and cuBLAS, Nsight Compute profiling, Docker and Compose, Helm and Kubernetes, MLflow, Prometheus, Grafana, OpenTelemetry, Terraform, GitHub Actions, four packages published to PyPI.

**Evidence.** Held-out protocols with Wilson and bootstrap intervals, pre-regis­tra­tion with a smallest effect size fixed before the first seed, matched controls, Merkle-chained traces and Ed25519 attestation. When a result does not survive re-measurement, the repository withdraws it and says so — several here do. Every figure on this page is reconciled with its source in [`docs/PROFILE_CLAIMS.md`](docs/PROFILE_CLAIMS.md).

**Research.** Ten peer-reviewed public­a­tions, eight in IEEE venues, on multi-agent and federated deep rein­force­ment learning for UAV-assisted, RIS-assisted and space–air–ground networks.

---

## LLM, Agentic AI & AI Assurance

<table width="100%">
<tr>
<td width="50%" valign="top">

<a href="https://github.com/kabNath/boussole-assistant-ventes"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/boussole.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/boussole-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/boussole-anim.webp"><img src="assets/profile/projects/boussole-anim-light.webp" width="100%" alt="Boussole: a question enters a router that splits into a read-only SQL store and a hybrid retrieval index; both feed an evidence-validation gate that produces an answer with rows and citations, with two separate serving adapters below."></picture></a>

### [Boussole](https://github.com/kabNath/boussole-assistant-ventes)

Local-first BI copilot — the full lifecycle in one repository.

![LoRA](https://img.shields.io/badge/-LoRA-0EA5E9?style=flat-square)
![GGUF](https://img.shields.io/badge/-GGUF-0EA5E9?style=flat-square)
![RAG](https://img.shields.io/badge/-Hybrid%20RAG-0EA5E9?style=flat-square)
![Kubernetes](https://img.shields.io/badge/-Helm%20%2F%20k8s-0EA5E9?style=flat-square&logo=kubernetes&logoColor=white)

**Problem.** Business users cannot write SQL, and an LLM that writes it for them will also invent the numbers it reports.

- Fine-tuned **two adapters** from Qwen2.5-1.5B — text-to-SQL and agentic — through SFT, GRPO/RLVR and distil­la­tion.
- Built a **numeric veri­fic­a­tion gate**: the prose answer is checked against the rows the query actually returned, over a read-only connection.
- Shipped the quantised model to **WebAssembly**: the live demo runs real inference in your browser with no endpoint.

**Measured**, 139 held-out cases: SQL task success **44/139 (31.65%)**, Wilson 95% 24.5–39.8. Agent correct-answer episodes **28/139 (20.14%)**. Full denom­in­ators, the conditional 28/33 score and the failure modes are in the [evaluation report](https://github.com/kabNath/boussole-assistant-ventes/blob/master/results/2026-12-19-final/README.md).

[Repo](https://github.com/kabNath/boussole-assistant-ventes) · [Live demo](https://huggingface.co/spaces/Nathan226/Boussole-Demo) · [Models](https://huggingface.co/Nathan226/Boussole-SQL-1.5B) · [Dataset](https://huggingface.co/datasets/Nathan226/Boussole-Dataset) · [Archi­tec­ture](https://github.com/kabNath/boussole-assistant-ventes/blob/master/docs/ARCHITECTURE.md)

</td>
<td width="50%" valign="top">

<a href="https://github.com/kabNath/vidimus"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/vidimus.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/vidimus-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/vidimus-anim.webp"><img src="assets/profile/projects/vidimus-anim-light.webp" width="100%" alt="Vidimus: timestamped event chips on a baseline rise through a Merkle tree to a signed envelope, which an independent verifier checks across a dashed offline gap using a pinned trust key."></picture></a>

### [Vidimus](https://github.com/kabNath/vidimus)

A trust layer for agent and LLM evaluation.

![Ed25519](https://img.shields.io/badge/-Ed25519-7C3AED?style=flat-square)
![Merkle](https://img.shields.io/badge/-Merkle-7C3AED?style=flat-square)
![OpenTelemetry](https://img.shields.io/badge/-OTel-7C3AED?style=flat-square&logo=opentelemetry&logoColor=white)
![Apache 2.0](https://img.shields.io/badge/-Apache%202.0-7C3AED?style=flat-square)

**Problem.** An evaluation report is a claim about the past. Nothing in the usual observ­ab­ility stack lets a third party check it was not edited after the fact.

- **Tamper-evident traces**: every interaction hashed and chained into a Merkle tree, RFC 6962 scheme, with the legacy rule still verifiable.
- **Calibrated metrics**: each score carries a bootstrap interval and an inter-judge agreement κ, not a bare point estimate.
- **Offline veri­fic­a­tion**: Ed25519 attest­a­tions checked against a pinned issuer key by a single-file browser verifier — no backend, no CDN.

**Scope, stated by the tool itself.** A signature proves integrity, not identity, and `verify` prints exactly which checks it ran and which it skipped. [Known limitations](https://github.com/kabNath/vidimus#known-limitations).

[Repo](https://github.com/kabNath/vidimus) · [Archi­tec­ture](https://github.com/kabNath/vidimus/blob/main/ARCHITECTURE.md) · [Browser verifier](https://github.com/kabNath/vidimus/blob/main/verifier/index.html) · [Used in production by Spec Conformance Agent](https://github.com/kabNath/spec-conformance-agentic)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

<div align="center">

<a href="https://github.com/kabNath/spec-conformance-agentic"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/spec-conformance-agent.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/spec-conformance-agent-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/spec-conformance-agent-anim.webp"><img src="assets/profile/projects/spec-conformance-agent-anim-light.webp" width="48.5%" alt="Spec Conformance Agent: a stack of specification documents feeds a clause cross-reference graph, which feeds a verdict matrix whose rows are colour-coded as committed, cited or routed to human review."></picture></a>

</div>

### [Spec Conformance Agent](https://github.com/kabNath/spec-conformance-agentic)

An agentic conformance engine over 3GPP and O-RAN specific­a­tions, on a full production stack.

![LangGraph](https://img.shields.io/badge/-LangGraph-0EA5E9?style=flat-square)
![Neo4j](https://img.shields.io/badge/-Neo4j-0EA5E9?style=flat-square&logo=neo4j&logoColor=white)
![Qdrant](https://img.shields.io/badge/-Qdrant-0EA5E9?style=flat-square)
![Next.js](https://img.shields.io/badge/-Next.js-0EA5E9?style=flat-square&logo=nextdotjs&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/-Prisma-0EA5E9?style=flat-square&logo=postgresql&logoColor=white)
![MCP](https://img.shields.io/badge/-MCP%20server-0EA5E9?style=flat-square)
![Terraform](https://img.shields.io/badge/-Terraform-0EA5E9?style=flat-square&logo=terraform&logoColor=white)

**Problem.** Checking a device imple­ment­a­tion against a 3GPP specific­a­tion means an engineer cross-reading thousands of clauses. The first pass is mechanical, but an LLM doing it will cite clauses that do not say what it claims.

- **Retrieval without embeddings as the primary path**: a clause cross-reference graph in Neo4j is walked directly, with Qdrant vector similarity only as a bounded fallback. Not chunk-and-embed RAG.
- **Determ­in­istic guards that run before any verdict commits.** The supporting excerpt must appear *verbatim* in the ingested clause, whitespace-normalised, at least four words — otherwise the verdict is forced to *insuf­fi­cient evidence*. A `gap` addi­tion­ally requires a shall/must sentence on the requirement's subject **and** agreement from a verifier in a different model family; same family, and it goes to a human.
- **Confidence calibrated against a reference set**, not taken from the model: tranche accuracy with a Wilson interval, and any tranche under ten reference items is marked uncal­ib­rated and routed to review.
- **The whole stack is wired, nothing is a placeholder**: Clerk multi-tenancy, Prisma / PostgreSQL, Cloudinary, an MCP server with signed per-call records, Terraform and an OIDC deploy workflow.

**Measured**, two passes over a 40-item expert gold set built from a 266-clause TS 38.331 v19.3.0 extract: committed verdicts were right **21/22** and **22/23** (Wilson 78–99 and 79–99), while **45.0%** and **42.5%** of require­ments were delib­er­ately routed to human review. That trade — high precision bought with coverage — is the design. Both passes score the same 40 items and those items were visible while the guards were written, so this is a self-built benchmark, not an independent evaluation; it is document-level review, not radio conformance certi­fic­a­tion. [Full protocol and limits](https://github.com/kabNath/spec-conformance-agentic/blob/main/EVAL.md).

[Repo](https://github.com/kabNath/spec-conformance-agentic) · [Evaluation](https://github.com/kabNath/spec-conformance-agentic/blob/main/EVAL.md) · [MCP integration](https://github.com/kabNath/spec-conformance-agentic/blob/main/docs/INTEGRATION.md) · [Self-hosting](https://github.com/kabNath/spec-conformance-agentic/blob/main/docs/SELF_HOSTING.md)

</td>
</tr>
</table>

---

## GPU Computing & AI-Native Wireless

<table width="100%">
<tr>
<td width="50%" valign="top">

<a href="https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/gpu-ai-ran-phy-lab.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/gpu-ai-ran-phy-lab-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/gpu-ai-ran-phy-lab-anim.webp"><img src="assets/profile/projects/gpu-ai-ran-phy-lab-anim-light.webp" width="100%" alt="GPU AI-RAN PHY Lab: a GPU package and die with lit compute tiles emits lanes of complex IQ data into an OFDM resource grid with a regular pilot pattern, which links out to three sector antenna masts."></picture></a>

### [GPU AI-RAN PHY Lab](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab)

A whole PHY chain, CPU reference to CUDA, that you can run.

![CUDA](https://img.shields.io/badge/-CUDA%20C%2B%2B-4F46E5?style=flat-square&logo=nvidia&logoColor=white)
![cuSolver](https://img.shields.io/badge/-cuBLAS-4F46E5?style=flat-square)
![Sionna](https://img.shields.io/badge/-Sionna-4F46E5?style=flat-square)
![PyPI](https://img.shields.io/pypi/v/airan-phy-lab?style=flat-square&logo=pypi&logoColor=white&label=&color=4F46E5)

**Problem.** AI-RAN papers report speedups that nobody can reproduce, because the baseline, the hardware and the code are never all published together.

- **Custom CUDA MMSE estimation** with cuSolver and cuBLAS, against a NumPy/CuPy reference held to ~1e-4.
- **Standards-based link simulation** with Sionna 5G LDPC and TR38.901 TDL, feeding link adaptation from measured curves.
- **Published as a package** with a release and a browser lab that reim­ple­ments the CPU path in JavaScript and self-checks against the Python reference vectors — the demo reports agreement to ~1e-7.

**Measured.** Corrected CPU experiments give a **+2.4 to +3.9 dB** MMSE gain with linear pilot inter­pol­a­tion. The earlier headline GPU speedup is **withdrawn pending re-measurement** — two RTX 4090 records disagree by 5.3× and the write-up says why. [Discrepancy note](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab/blob/main/results/BENCHMARK_DISCREPANCY.md).

[Repo](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab) · [Live demo](https://huggingface.co/spaces/Nathan226/airan-ofdm-static) · [PyPI](https://pypi.org/project/airan-phy-lab/) · [Release](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab/releases/latest) · [Technical guide](https://github.com/kabNath/gpu-accelerated-ai-ran-phy-lab/blob/main/docs/TECHNICAL_GUIDE.md)

</td>
<td width="50%" valign="top">

<a href="https://github.com/kabNath/cuda-phy-channel-estimation"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/cuda-phy-channel-estimation.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/cuda-phy-channel-estimation-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/cuda-phy-channel-estimation-anim.webp"><img src="assets/profile/projects/cuda-phy-channel-estimation-anim-light.webp" width="100%" alt="Three matrix planes showing the optimisation path — scattered single-thread work, shared-memory tiles, then a fully covered vendor-library block — beside a stepped DRAM, L2 and SM memory hierarchy, with relative throughput standpipes."></picture></a>

### [CUDA Channel Estimation](https://github.com/kabNath/cuda-phy-channel-estimation)

A kernel-optim­isa­tion case study, and the judgement behind it.

![CUDA](https://img.shields.io/badge/-CUDA%2012.8-4F46E5?style=flat-square&logo=nvidia&logoColor=white)
![Nsight](https://img.shields.io/badge/-Nsight-4F46E5?style=flat-square)
![sm_89](https://img.shields.io/badge/-sm__89-4F46E5?style=flat-square)
![CuPy](https://img.shields.io/badge/-CuPy-4F46E5?style=flat-square)

**Problem.** The textbook answer to a slow GEMM is shared-memory tiling. On a large-cache GPU that advice is often wrong, and the usual case studies never say when.

- Took the **batched complex GEMM** at the heart of MMSE down the canonical path: naive → shared-memory tiled → cuBLAS, all three checked against a double-precision CPU reference.
- **Explained the result instead of reporting it**: the 512 KB Wiener matrix and 8 MB batches fit inside the 4090's 72 MB L2, so the naive kernel is already L2-served and tiling has little DRAM traffic to cut.
- **Published the falsi­fic­a­tion recipe** — the exact Nsight Compute metrics and commands to confirm or refute that claim.

**Measured** at N=256, B=4096, complex64, RTX 4090, sm_89: cuBLAS **2.50×** the naive kernel, tiling only **1.14×**, all variants agreeing with the CPU reference to ~1.7e-7. One config­ur­a­tion, no gener­al­isa­tion claimed.

[Repo](https://github.com/kabNath/cuda-phy-channel-estimation) · [Profiling method](https://github.com/kabNath/cuda-phy-channel-estimation/blob/main/profiling/nsight.md)

</td>
</tr>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/kabNath/sionna-link-adaptation-drl"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/sionna-link-adaptation-drl.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/sionna-link-adaptation-drl-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/sionna-link-adaptation-drl-anim.webp"><img src="assets/profile/projects/sionna-link-adaptation-drl-anim-light.webp" width="100%" alt="A base-station mast transmits to a mobile terminal across a varying channel; ACK and NACK chips return along a dashed feedback path to a rising staircase of modulation-and-coding steps, beside a schematic error-rate curve."></picture></a>

### [Sionna Link Adaptation](https://github.com/kabNath/sionna-link-adaptation-drl)

Deep RL against the industry baseline, scored honestly.

![PPO](https://img.shields.io/badge/-PPO-0D9488?style=flat-square)
![PyTorch](https://img.shields.io/badge/-PyTorch-0D9488?style=flat-square&logo=pytorch&logoColor=white)
![Gymnasium](https://img.shields.io/badge/-Gymnasium-0D9488?style=flat-square)
![3GPP](https://img.shields.io/badge/-3GPP%2038.214-0D9488?style=flat-square)

**Problem.** Papers show RL beating link adaptation by comparing against an untuned baseline. Tune OLLA properly and the picture changes.

- Built a **self-contained PPO agent** and a **tuned OLLA baseline** over the full 28-index 3GPP MCS table, under non-stationary SNR with handover-style ±8 dB jumps.
- Kept the simulator **behind one interface** so the NumPy calibrated-BLER backend and a Sionna GPU backend are inter­change­able.
- Reported the **head-to-head table rather than a headline**.

**Measured.** OLLA leads at 5, 10, 15 and 20 dB; PPO matches it only at 0 dB (126 ± 113 vs 128 ± 114, 40 episodes per point) and beats random across the range. The result worth noting is that PPO gets there from ACK/NACK feedback alone in ~3 minutes of CPU training. The Sionna backend is an integration sketch, not the simulator behind these runs.

[Repo](https://github.com/kabNath/sionna-link-adaptation-drl)

</td>
<td width="50%" valign="top">

<a href="https://github.com/kabNath/federated-csi-feedback"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/federated-csi-feedback.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/federated-csi-feedback-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/federated-csi-feedback-anim.webp"><img src="assets/profile/projects/federated-csi-feedback-anim-light.webp" width="100%" alt="Four client terminals, each with its own local encoder and a visibly different channel signature, send updates along arcs converging on a central aggregation node, which broadcasts back and produces a reconstructed angular-delay CSI map."></picture></a>

### [Federated CSI Feedback](https://github.com/kabNath/federated-csi-feedback)

Federated compression, and the comparison that corrected itself.

![FedAvg](https://img.shields.io/badge/-FedAvg-0D9488?style=flat-square)
![CsiNet](https://img.shields.io/badge/-CsiNet-0D9488?style=flat-square)
![ONNX](https://img.shields.io/badge/-ONNX-0D9488?style=flat-square&logo=onnx&logoColor=white)
![PyPI](https://img.shields.io/pypi/v/federated-csi-feedback?style=flat-square&logo=pypi&logoColor=white&label=&color=0D9488)

**Problem.** Federated learning is often reported as free: same accuracy, better privacy. That conclusion usually comes from tuning the federated arm and not the centralised one.

- Built a **CsiNet-style autoencoder** over an angular-delay repres­ent­a­tion with IID and non-IID parti­tioning and FedAvg aggregation.
- **Tuned both arms on a separate validation split** and re-ran the comparison, which overturned the project's own earlier parity claim.
- Exported **four model arms to ONNX** — centralised, federated IID, federated non-IID, local-only — so the browser demo compares all four on a channel you generate, with a PyTorch reference self-check.

**Measured.** Centralised leads by **0.544 dB NMSE**, 95% bootstrap CI [−0.720, −0.307], over four evaluation seeds, one tuning seed and a limited grid. Channels are synthetic, not a stand­ard­ised 3GPP simulator. [Fair comparison report](https://github.com/kabNath/federated-csi-feedback/blob/main/results/FAIR_COMPARISON.md).

[Repo](https://github.com/kabNath/federated-csi-feedback) · [Live demo](https://huggingface.co/spaces/Nathan226/federated-csi-static) · [Model](https://huggingface.co/Nathan226/federated-csi-feedback) · [PyPI](https://pypi.org/project/federated-csi-feedback/)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

<div align="center">

<a href="https://github.com/kabNath/Camoe"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/camoe.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/camoe-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/camoe-anim.webp"><img src="assets/profile/projects/camoe-anim-light.webp" width="48.5%" alt="A router reading a channel-quality gauge chooses between a nearby local fallback expert and, across a long wireless hop, a cluster of larger remote specialist experts reached by paths of differing weight."></picture></a>

</div>

### [CAMoE — Channel-Aware Mixture-of-Experts](https://github.com/kabNath/Camoe)

Routing between a local fallback and remote specialists, decided by link quality — and a pre-registered experiment to test whether that helps.

![PyTorch](https://img.shields.io/badge/-PyTorch-0D9488?style=flat-square&logo=pytorch&logoColor=white)
![Pre-registered](https://img.shields.io/badge/-Pre--registered-0D9488?style=flat-square)
![60 seeds](https://img.shields.io/badge/-60%20seeds-0D9488?style=flat-square)
![ONNX](https://img.shields.io/badge/-ONNX-0D9488?style=flat-square&logo=onnx&logoColor=white)
![PyPI](https://img.shields.io/pypi/v/camoe?style=flat-square&logo=pypi&logoColor=white&label=&color=0D9488)

**Problem.** An edge device can answer locally or send the query to a stronger remote model. If the radio link is poor, the remote answer arrives late or not at all — so the router should see the channel. The obvious objection is that any extra input would help, channel or not.

- **Designed the experiment against its own objection**: three matched arms — channel-aware, blind, and a *decoy* that receives an input of the same shape carrying no channel information — so the contrast isolates the channel signal rather than the extra feature.
- **Pre-registered the protocol before the first seed**, fixing the smallest effect size of interest at 3.0 points, and wrote an analysis script that *refuses* to compute the contrast until all 60 seeds are present — a refusal that was exercised at 40.
- **Shipped all three arms to ONNX**, so the browser lab routes a query, draws the routing map and runs a batch experiment client-side.

**Measured**, 60 paired seeds: channel-aware minus decoy **+3.699 accuracy points**, 95% bootstrap CI **[+2.163, +5.210]**, paired *t* = 4.700, *p* < 0.0001. The interval excludes zero, so the advantage is real — and its lower bound sits *below* the 3-point threshold fixed in advance, so an effect below practical relevance stays compatible with the data. The communication-cost contrast is inconclusive. This is a small synthetic model, not a deployed LLM. [Pre-registration](https://github.com/kabNath/Camoe/blob/main/PREREGISTRATION.md) · [Confirmatory report](https://github.com/kabNath/Camoe/blob/main/results/CONFIRMATORY_RESULT.md)

[Repo](https://github.com/kabNath/Camoe) · [Live demo](https://huggingface.co/spaces/Nathan226/camoe-static) · [Model](https://huggingface.co/Nathan226/camoe-channel-aware-moe) · [PyPI](https://pypi.org/project/camoe/) · [Model card](https://github.com/kabNath/Camoe/blob/main/MODEL_CARD.md)

</td>
</tr>
</table>

---

## Quant­it­ative ML & Decision Systems

<table width="100%">
<tr>
<td width="50%" valign="top">

<a href="https://github.com/kabNath/frix-project"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/frix.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/frix-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/frix-anim.webp"><img src="assets/profile/projects/frix-anim-light.webp" width="100%" alt="Two opposing staircases of order-book depth around a marked spread, an execution schedule of child orders along a horizon ribbon, and three policy lanes feeding a stacked cost-attribution block."></picture></a>

### [FRIX](https://github.com/kabNath/frix-project)

A friction-realistic execution benchmark, and a null result.

![PPO / SAC](https://img.shields.io/badge/-PPO%20%2F%20SAC-D97706?style=flat-square)
![LOB](https://img.shields.io/badge/-Order%20book-D97706?style=flat-square)
![Almgren-Chriss](https://img.shields.io/badge/-Almgren-D97706?style=flat-square)
![PyPI](https://img.shields.io/pypi/v/frix?style=flat-square&logo=pypi&logoColor=white&label=&color=D97706)

**Problem.** Execution-RL results usually come from simulators that quietly make trading free. Remove queue position, fees and adverse selection, and almost anything beats TWAP.

- Built the **friction model first**: matching and queue contention, exchange fees, partial fills, latency, and adverse selection charged over an explicit horizon.
- Benchmarked **classical schedules against PPO/SAC and an LLM meta-controller** under one shared cost model.
- **Decomposed imple­ment­a­tion shortfall** into price, fees and adverse selection — the browser demo shows a passive strategy with the lowest fees and the worst total, which is the whole argument for the split.

**Measured.** No learned policy beat the selected classical reference on the reported BTC and ETH windows; the LLM was run on BTC only. The repository marks those real-data estimates **provisional** — the reference was chosen on the test set and has not been recomputed under the corrected protocol.

[Repo](https://github.com/kabNath/frix-project) · [Live demo](https://huggingface.co/spaces/Nathan226/frix-static) · [Benchmark spec](https://github.com/kabNath/frix-project/blob/main/docs/FRIX_execution_benchmark_spec.md) · [PyPI](https://pypi.org/project/frix/)

</td>
<td width="50%" valign="top">

<a href="https://github.com/kabNath/Market-regime-engine"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/market-regime-engine.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/market-regime-engine-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/market-regime-engine-anim.webp"><img src="assets/profile/projects/market-regime-engine-anim-light.webp" width="100%" alt="Six indicator columns feed a classifier that emits four regime tiles at different elevations — bull, neutral, bear and crisis — into a slatted risk gate topped by a kill-switch, with bounded exposure leaving it."></picture></a>

### [Market Regime Engine](https://github.com/kabNath/Market-regime-engine)

The risk layer around a signal, not the signal.

![Walk-forward](https://img.shields.io/badge/-Walk--forward-D97706?style=flat-square)
![Risk parity](https://img.shields.io/badge/-Inverse%20vol-D97706?style=flat-square)
![Kill-switch](https://img.shields.io/badge/-Kill--switch-D97706?style=flat-square)
![Python](https://img.shields.io/badge/-Python%203.10%2B-D97706?style=flat-square&logo=python&logoColor=white)

**Problem.** Public trading repos­it­ories stop at a backtest. The hard part is what runs after you have a signal: detecting that the market changed character, and halting auto­mat­ic­ally at 3 a.m. when it did.

- A **six-indicator classifier** over BULL / NEUTRAL / BEAR / CRISIS with hard crisis gates that override the score, so a tail event is never labelled merely bearish. Every call explains itself itself.
- **Risk plumbing**: inverse-volatility weights, a portfolio volatility target, a gross exposure cap and top-N concen­tra­tion.
- **Look-ahead made impossible, not just avoided**: the walk-forward protocol is enforced by a unit test, and frictions are charged on every unit of turnover.

**Measured** on the demo strategy over synthetic tapes: 0 bps round-trip gives CAGR +0.49%, Sharpe 0.10; at 20 bps it is CAGR −0.41% — the cost drag is the point. Stress scenarios cut drawdown to −16% to −26% against −65% for the asset. These are illus­trative runs, not an out-of-sample backtest, and the repository is a sanitised extraction with no proprietary alpha in it.

[Repo](https://github.com/kabNath/Market-regime-engine)

</td>
</tr>
<tr>
<td colspan="2" valign="top">

<div align="center">

<a href="https://github.com/kabNath/AI-Capital"><picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/profile/projects/ai-capital.webp"><source media="(prefers-reduced-motion: reduce)" srcset="assets/profile/projects/ai-capital-light.webp"><source media="(prefers-color-scheme: dark)" srcset="assets/profile/projects/ai-capital-anim.webp"><img src="assets/profile/projects/ai-capital-anim-light.webp" width="48.5%" alt="Nine cross-asset tracks feed a scoring block; three selected assets rise out of the field into inverse-volatility weights, pass vol-target and hard-cap chevrons, and resolve into a single stacked allocation column."></picture></a>

</div>

### [AI-Capital](https://github.com/kabNath/AI-Capital)

A systematic cross-asset allocation system, iterated under out-of-sample discipline.

![QuantConnect](https://img.shields.io/badge/-QuantConnect-D97706?style=flat-square)
![Cross-asset](https://img.shields.io/badge/-9%20assets-D97706?style=flat-square)
![Vol target](https://img.shields.io/badge/-Vol%20target-D97706?style=flat-square)
![Paper trading](https://img.shields.io/badge/-Paper%20trading-D97706?style=flat-square)

**Problem.** A backtest is a hypothesis. Most retail systematic strategies never get tested against data the model has not seen, and never state what would make them stop.

- **Multi-frequency decision loop**: monthly full rebalance, a daily CRISIS check that forces 95% into short treasuries on high volatility with weak breadth, a weekly opportunity scan, and a trailing-drawdown monitor three times a week.
- **Scoring on two axes** — cross-sectional rank and volatility-normalised momentum over 1/3/12 months — then top-3 selection with a correlation filter, inverse-volatility weights, per-asset caps, a 10% volatility target and a 95% hard cap.
- **Variants rejected on evidence**: extended universes, different concen­tra­tion levels and macro overlays were all tested and dropped, with the bias audit (look-ahead, weight-cap, volatility-estimation pitfalls) written up rather than summarised.

**Measured**, 2010–2026: CAGR **12.46%**, max drawdown **−17.1%**, Sharpe **0.633**, Calmar 0.729, beta vs SPY 0.325. These are **backtest** figures and the repository treats them as hypotheses; the out-of-sample record is **paper trading** begun in May 2026. No realised return and no managed capital are claimed, and the public repository is a repres­ent­ative archi­tec­ture sample.

[Repo](https://github.com/kabNath/AI-Capital) · [Methodology](https://github.com/kabNath/AI-Capital/blob/main/docs/methodology.md) · [Metrics](https://github.com/kabNath/AI-Capital/blob/main/results/metrics-table.md)

</td>
</tr>
</table>

---

## Tech stack

Grouped by what I use it for. Every entry is something these eleven repositories
actually contain — a manifest that declares it, source that imports it, or a file
written in it — not a list of things the role is expected to know. The evidence for
each is recorded in [`scripts/build_tech_stack.py`](scripts/build_tech_stack.py).

<img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=python&logoColor=5B8FBC" width="56" alt="Python"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=pytorch&logoColor=EE4C2C" width="56" alt="PyTorch"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=huggingface&logoColor=FFD21E" width="56" alt="Hugging Face"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=nvidia&logoColor=76B900" width="56" alt="NVIDIA CUDA"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=onnx&logoColor=5193F8" width="56" alt="ONNX"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=langchain&logoColor=7FC8FF" width="56" alt="LangChain"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=neo4j&logoColor=6699D0" width="56" alt="Neo4j"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=qdrant&logoColor=E54B6C" width="56" alt="Qdrant"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=fastapi&logoColor=009688" width="56" alt="FastAPI"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=typescript&logoColor=5591D3" width="56" alt="TypeScript"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=react&logoColor=61DAFB" width="56" alt="React"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=postgresql&logoColor=6385E9" width="56" alt="PostgreSQL"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=docker&logoColor=6172FF" width="56" alt="Docker"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=kubernetes&logoColor=5687ED" width="56" alt="Kubernetes"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=opentelemetry&logoColor=8A8A8A" width="56" alt="OpenTelemetry"> <img src="https://img.shields.io/badge/%20-334155?style=for-the-badge&logo=githubactions&logoColor=2088FF" width="56" alt="GitHub Actions">

<table width="100%">
<tr>
<td width="50%" valign="top">

**LLM Engineering**

![PyTorch](https://img.shields.io/badge/-PyTorch-0EA5E9?style=flat-square&logo=pytorch&logoColor=white) ![Transformers](https://img.shields.io/badge/-Transformers-0EA5E9?style=flat-square&logo=huggingface&logoColor=white) ![PEFT / LoRA](https://img.shields.io/badge/-PEFT%20%2F%20LoRA-0EA5E9?style=flat-square) ![QLoRA · NF4](https://img.shields.io/badge/-QLoRA%20%C2%B7%20NF4-0EA5E9?style=flat-square) ![TRL / GRPO](https://img.shields.io/badge/-TRL%20%2F%20GRPO-0EA5E9?style=flat-square) ![GGUF · llama.cpp](https://img.shields.io/badge/-GGUF%20%C2%B7%20llama.cpp-0EA5E9?style=flat-square) ![ONNX](https://img.shields.io/badge/-ONNX-0EA5E9?style=flat-square&logo=onnx&logoColor=white) ![ONNX Runtime Web](https://img.shields.io/badge/-ONNX%20Runtime%20Web-0EA5E9?style=flat-square) ![Ollama](https://img.shields.io/badge/-Ollama-0EA5E9?style=flat-square&logo=ollama&logoColor=white) ![Gradio](https://img.shields.io/badge/-Gradio-0EA5E9?style=flat-square&logo=gradio&logoColor=white) ![Streamlit](https://img.shields.io/badge/-Streamlit-0EA5E9?style=flat-square&logo=streamlit&logoColor=white)

</td>
<td width="50%" valign="top">

**Agentic AI**

![LangGraph](https://img.shields.io/badge/-LangGraph-7C3AED?style=flat-square&logo=langchain&logoColor=white) ![LangChain](https://img.shields.io/badge/-LangChain-7C3AED?style=flat-square&logo=langchain&logoColor=white) ![MCP](https://img.shields.io/badge/-MCP-7C3AED?style=flat-square&logo=modelcontextprotocol&logoColor=white) ![Anthropic SDK](https://img.shields.io/badge/-Anthropic%20SDK-7C3AED?style=flat-square&logo=anthropic&logoColor=white) ![OpenAI SDK](https://img.shields.io/badge/-OpenAI%20SDK-7C3AED?style=flat-square) ![Neo4j](https://img.shields.io/badge/-Neo4j-7C3AED?style=flat-square&logo=neo4j&logoColor=white) ![Qdrant](https://img.shields.io/badge/-Qdrant-7C3AED?style=flat-square&logo=qdrant&logoColor=white) ![Chroma](https://img.shields.io/badge/-Chroma-7C3AED?style=flat-square)

</td>
</tr>
<tr>
<td width="50%" valign="top">

**Deep Learning**

![PyTorch](https://img.shields.io/badge/-PyTorch-4F46E5?style=flat-square&logo=pytorch&logoColor=white) ![Gymnasium](https://img.shields.io/badge/-Gymnasium-4F46E5?style=flat-square) ![Stable-Baselines3](https://img.shields.io/badge/-Stable--Baselines3-4F46E5?style=flat-square) ![NumPy](https://img.shields.io/badge/-NumPy-4F46E5?style=flat-square&logo=numpy&logoColor=white) ![SciPy](https://img.shields.io/badge/-SciPy-4F46E5?style=flat-square&logo=scipy&logoColor=white)

</td>
<td width="50%" valign="top">

**GPU Computing**

![CUDA C++](https://img.shields.io/badge/-CUDA%20C%2B%2B-22C55E?style=flat-square&logo=nvidia&logoColor=white) ![cuBLAS](https://img.shields.io/badge/-cuBLAS-22C55E?style=flat-square&logo=nvidia&logoColor=white) ![cuSolver](https://img.shields.io/badge/-cuSolver-22C55E?style=flat-square&logo=nvidia&logoColor=white) ![Nsight Compute](https://img.shields.io/badge/-Nsight%20Compute-22C55E?style=flat-square&logo=nvidia&logoColor=white) ![CuPy](https://img.shields.io/badge/-CuPy-22C55E?style=flat-square) ![C++](https://img.shields.io/badge/-C%2B%2B-22C55E?style=flat-square&logo=cplusplus&logoColor=white)

</td>
</tr>
<tr>
<td width="50%" valign="top">

**MLOps**

![Docker](https://img.shields.io/badge/-Docker-0D9488?style=flat-square&logo=docker&logoColor=white) ![Compose](https://img.shields.io/badge/-Compose-0D9488?style=flat-square&logo=docker&logoColor=white) ![Kubernetes](https://img.shields.io/badge/-Kubernetes-0D9488?style=flat-square&logo=kubernetes&logoColor=white) ![Helm](https://img.shields.io/badge/-Helm-0D9488?style=flat-square&logo=helm&logoColor=white) ![Terraform](https://img.shields.io/badge/-Terraform-0D9488?style=flat-square&logo=terraform&logoColor=white) ![GitHub Actions](https://img.shields.io/badge/-GitHub%20Actions-0D9488?style=flat-square&logo=githubactions&logoColor=white) ![MLflow](https://img.shields.io/badge/-MLflow-0D9488?style=flat-square&logo=mlflow&logoColor=white) ![pytest](https://img.shields.io/badge/-pytest-0D9488?style=flat-square&logo=pytest&logoColor=white) ![Ruff](https://img.shields.io/badge/-Ruff-0D9488?style=flat-square&logo=ruff&logoColor=white) ![mypy](https://img.shields.io/badge/-mypy-0D9488?style=flat-square) ![pre-commit](https://img.shields.io/badge/-pre--commit-0D9488?style=flat-square&logo=precommit&logoColor=white)

</td>
<td width="50%" valign="top">

**Observability**

![OpenTelemetry](https://img.shields.io/badge/-OpenTelemetry-D97706?style=flat-square&logo=opentelemetry&logoColor=white) ![Prometheus](https://img.shields.io/badge/-Prometheus-D97706?style=flat-square&logo=prometheus&logoColor=white) ![Grafana](https://img.shields.io/badge/-Grafana-D97706?style=flat-square&logo=grafana&logoColor=white)

</td>
</tr>
<tr>
<td width="50%" valign="top">

**Software Engineering**

![Python](https://img.shields.io/badge/-Python-2563EB?style=flat-square&logo=python&logoColor=white) ![TypeScript](https://img.shields.io/badge/-TypeScript-2563EB?style=flat-square&logo=typescript&logoColor=white) ![React](https://img.shields.io/badge/-React-2563EB?style=flat-square&logo=react&logoColor=white) ![Next.js](https://img.shields.io/badge/-Next.js-2563EB?style=flat-square&logo=nextdotjs&logoColor=white) ![Node.js](https://img.shields.io/badge/-Node.js-2563EB?style=flat-square&logo=nodedotjs&logoColor=white) ![FastAPI](https://img.shields.io/badge/-FastAPI-2563EB?style=flat-square&logo=fastapi&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/-PostgreSQL-2563EB?style=flat-square&logo=postgresql&logoColor=white) ![Prisma](https://img.shields.io/badge/-Prisma-2563EB?style=flat-square&logo=prisma&logoColor=white) ![DuckDB](https://img.shields.io/badge/-DuckDB-2563EB?style=flat-square&logo=duckdb&logoColor=white) ![Pydantic](https://img.shields.io/badge/-Pydantic-2563EB?style=flat-square&logo=pydantic&logoColor=white) ![Tailwind CSS](https://img.shields.io/badge/-Tailwind%20CSS-2563EB?style=flat-square&logo=tailwindcss&logoColor=white) ![Vitest](https://img.shields.io/badge/-Vitest-2563EB?style=flat-square&logo=vitest&logoColor=white) ![Bash](https://img.shields.io/badge/-Bash-2563EB?style=flat-square&logo=gnubash&logoColor=white) ![PowerShell](https://img.shields.io/badge/-PowerShell-2563EB?style=flat-square)

</td>
<td width="50%" valign="top">

**Scientific Computing**

![Sionna](https://img.shields.io/badge/-Sionna-0891B2?style=flat-square) ![NumPy](https://img.shields.io/badge/-NumPy-0891B2?style=flat-square&logo=numpy&logoColor=white) ![SciPy](https://img.shields.io/badge/-SciPy-0891B2?style=flat-square&logo=scipy&logoColor=white) ![pandas](https://img.shields.io/badge/-pandas-0891B2?style=flat-square&logo=pandas&logoColor=white) ![Matplotlib](https://img.shields.io/badge/-Matplotlib-0891B2?style=flat-square)

</td>
</tr>
</table>

---

## Research & engineering interests

<table width="100%">
<tr>
<td width="50%" valign="top">

**LLM engineering.** Getting small open models to do specific work reliably:
supervised fine-tuning and preference methods, quantisation down to 4 bits, and
inference that runs where the data already is rather than behind an API.

**Agentic systems.** Bounded state machines over free-running loops. Tool budgets,
retrieval that can be traced back to a clause, and a verifier between the model and
the answer.

**AI assurance.** The part that decides whether any of the above can be trusted:
tamper-evident traces, calibrated metrics with intervals, pre-registered protocols,
and attestations a third party can check without taking my word for it.

**GPU computing.** Writing the kernel rather than calling one — shared-memory
tiling, numerical stability in mixed precision, and profiling that says where the
time actually went.

</td>
<td width="50%" valign="top">

**Distributed learning.** Federated training under non-IID data: what aggregation
costs in accuracy, what it buys in privacy, and how to measure both honestly rather
than reporting the run that worked.

**AI-native wireless.** Learned components inside the physical and MAC layers —
channel estimation, link adaptation, CSI compression — held to the same standard as
the signal-processing baselines they are meant to replace.

**Non-terrestrial networks.** UAV and satellite links as a resource-allocation
problem: trajectories, reconfigurable surfaces, and multi-agent policies for
coverage that has to work when the ground infrastructure does not.

**Quantitative ML.** Decision systems under non-stationarity, where the hard part is
not the model but knowing when it has stopped working — regime detection, execution
cost, and out-of-sample discipline.

</td>
</tr>
</table>

---

## GitHub activity

Three cards in one image, generated by [`scripts/github_cards.py`](scripts/github_cards.py)
from the git history of the eleven project repositories and refreshed weekly by
[a workflow](.github/workflows/refresh-cards.yml). No third-party card service and no
GitHub API, so nothing here breaks when someone else's endpoint changes. The layout lives
inside the SVG — a two-up arrangement for a desktop column, the same three cards stacked
for a phone — because `<picture>` can choose which file loads but cannot restructure a
grid.

**What is counted.** Commits are the 195 authored by `kabNath`
across those eleven repositories between 2026-05-14 and today, under the three
email identities listed in the script; 88 commits by
assistants and tooling are excluded and itemised in
[`data/github_cards.json`](data/github_cards.json). Language bytes are tracked source at
HEAD, excluding lock files, vendored trees, notebooks, data, prose — and this profile
repository in full, whose Python generates illustrations and whose WebP files are output,
not evidence. Private and university work is not here, so these figures are a floor, not a
total.

<!-- github-cards:begin -->
<picture>
<source media="(max-width: 500px) and (prefers-color-scheme: dark)" srcset="assets/profile/cards/activity-cards-mobile.svg">
<source media="(max-width: 500px)" srcset="assets/profile/cards/activity-cards-mobile-light.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/profile/cards/activity-cards.svg">
<img src="assets/profile/cards/activity-cards-light.svg" width="100%" alt="Three cards generated from the git history of 11 public repositories. Engineering footprint: 11 repositories, 195 commits authored by kabNath, 10 with CI, 7 release tags, 11 licensed, 12 languages. Most used languages by bytes of source: Python 67.7%, TypeScript 13.4%, HTML 7.1%, JavaScript 6.0%. Commits per month, most recent six: 26-05 25, 26-06 27, 26-07 22, 26-10 82, 26-12 39. Current streak 1 days, longest 2. Counted from 2026-05-14; assistant and tooling commits excluded; this profile repository excluded from language bytes.">
</picture>

**Without the image:** 11 public project repositories · 195 commits authored · 10 of 11 with CI · 7 release tags · 11 of 11 licensed · 12 languages, led by Python 67.7%, TypeScript 13.4%, HTML 7.1%, JavaScript 6.0% · current streak 1 days, longest 2. Counted from 2026-05-14; 88 commits by assistants and tooling excluded.
<!-- github-cards:end -->

---

## Research

PhD candidate at **National Taipei University of Technology**. Ten peer-reviewed public­a­tions, eight in IEEE venues, on multi-agent and federated deep rein­force­ment learning for UAV-assisted, RIS-assisted and space–air–ground integrated networks. Member of the NVIDIA 6G Developer Program.

| Year | Venue | Work |
|---|---|---|
| 2026 | IEEE Open Journal of Vehicular Technology | Joint trajectory and RIS phase-shift design for RIS-assisted SAGIN: an FL-MADRL approach · [DOI](https://doi.org/10.1109/OJVT.2026.3668772) |
| 2025 | IEEE Internet of Things Journal | Joint UAV 3D trajectory and resource allocation for integrated LEO satellite and multi-UAV marine IoT networks · [DOI](https://doi.org/10.1109/JIOT.2025.3598332) |
| 2024 | IEEE Open Journal of Vehicular Technology | Multi-agent deep RL for joint 3D traject­ories and phase shifts in RIS-assisted UAV commu­nic­a­tions · [DOI](https://doi.org/10.1109/OJVT.2024.3486197) |
| 2025 | IEEE VTC2025-Fall | Optimizing drone base station deployment and RIS phase-shifts in SAGIN through deep RL · [DOI](https://doi.org/10.1109/vtc2025-fall65116.2025.11310283) |
| 2026 | IEEE CCNC | UAV-enabled ISAC for fish-school detection using a vision transformer and deep RL · [DOI](https://doi.org/10.1109/ccnc65079.2026.11366523) |

[Full list on ORCID](https://orcid.org/0009-0006-8255-8711)

---

## Contact

[LinkedIn](https://www.linkedin.com/in/wendenda-nathanael-kabore-87b7b3272/) · [ORCID](https://orcid.org/0009-0006-8255-8711) · [Hugging Face](https://huggingface.co/Nathan226) · [Email](mailto:nooptanio2007@gmail.com) · Taipei, Taiwan

<sub>Artwork is original, generated by <a href="scripts/render_profile_assets.py">scripts/render_profile_assets.py</a>; no diagram depicts a measured value. Every figure quoted here is reconciled with its source in <a href="docs/PROFILE_CLAIMS.md">docs/PROFILE_CLAIMS.md</a>, and <a href="scripts/check_profile.py">scripts/check_profile.py</a> verifies the links, assets and markup.</sub>

# Profile claims register

Every quantitative or categorical statement on the profile README is listed here with its
source, the exact denominator, and its verification status. Nothing appears on the README
that is not `verified` below.

**Verification date:** 21 December 2026.
**Method:** each repository cloned at the commit listed, READMEs and results documents read
in full, external artefacts checked through a live browser session (Hugging Face API,
GitHub REST API, ORCID public API, PyPI JSON API).

| Status | Meaning |
|---|---|
| `verified` | Confirmed against the cited file or live endpoint on the date above. Publishable. |
| `needs-confirmation` | Stated by the author, plausible, but no public source exists to check it. Publishable only in the author's own voice, or omitted. |
| `exclude` | Not publishable: withdrawn, contradicted, or about something that does not exist. |

---

## 1. Identity and affiliation

| Claim | Source | Status | Note |
|---|---|---|---|
| Name: Wendenda Nathanael Kaboré | GitHub user record (`name`), ORCID `0009-0006-8255-8711` | `verified` | ORCID renders it without diacritics; the README uses the accented form. |
| PhD student, National Taipei University of Technology | ORCID employments: `National Taipei University of Technology`, role `PhD Student` | `verified` | README says "PhD candidate"; the public record says "PhD Student". Both are used; the README wording is the author's own. |
| Located in Taipei, Taiwan | GitHub user record (`location`) | `verified` | |
| 10 peer-reviewed publications | ORCID works list, 10 entries, 2023–2026 | `verified` | Breakdown below. |
| 8 of those in IEEE venues | ORCID works list | `verified` | IEEE: OJVT ×2, IoT-J, CCNC ×2, VTC2025-Fall, APWCS ×2. Non-IEEE: *Information* (MDPI, 2024), *Sensors* (MDPI, 2023). |
| GPA 4.00 / 4.00 | Author-stated; present in the previous README | `needs-confirmation` | **Removed from the new README.** No public source. Restore on request. |
| NVIDIA 6G Developer Program member | Author-stated; present in the previous README | `needs-confirmation` | Kept, worded strictly as programme membership. It is not an affiliation with NVIDIA and the README does not present it as one. |
| Advisors: Prof. Hsin-Piao Lin, Assoc. Prof. Rong-Terng Juang | Author-stated | `needs-confirmation` | Kept; low risk, and named co-author on at least one submitted manuscript. |
| Email `nooptanio2007@gmail.com` | Already published by the author in the previous README | `verified` | Carried over unchanged. Say the word and it goes. |

### Publication list as recorded in ORCID

| Year | Venue | Type |
|---|---|---|
| 2026 | IEEE Open Journal of Vehicular Technology — *Joint Trajectory and RIS Phase Shift Design for RIS-Assisted SAGIN: A FL-MADRL Approach* | journal |
| 2026 | IEEE CCNC — *Aerial Base Station enabled the Rocket Communication System* | conference |
| 2026 | IEEE CCNC — *UAV-Enabled ISAC System for Fish School Detection Using Vision Transformer and Deep Reinforcement Learning* | conference |
| 2025 | IEEE Internet of Things Journal — *Joint UAV 3D Trajectory and Resource Allocation for Integrated LEO Satellite and Multi-UAV-Enabled Marine IoT Networks* | journal |
| 2025 | IEEE VTC2025-Fall — *Optimizing drone base station deployments and RIS phase-shifts in SAGIN systems through deep reinforcement learning* | conference |
| 2025 | IEEE APWCS — *Performance Analysis of Aerial Base Station Deployment in Satellite Wireless Communication* | conference |
| 2025 | IEEE APWCS — *UAV 3D Trajectory Design in Space-Air-Sea Integrated Networks for Marine IoT Systems Using Deep Reinforcement Learning* | conference |
| 2024 | IEEE Open Journal of Vehicular Technology — *Multi-Agent Deep Reinforcement Learning Based Optimizing Joint 3D Trajectories and Phase Shifts in RIS-Assisted UAV-Enabled Wireless Communications* | journal |
| 2024 | *Information* (MDPI) — *Optimizing the Deployment of an Aerial Base Station and the Phase-Shift of a Ground RIS …* | journal |
| 2023 | *Sensors* (MDPI) — *Deep Learning-Based Link Quality Estimation for RIS-Assisted UAV-Enabled Wireless Communications System* | journal |

---

## 2. Repository inventory

GitHub reports **12 public repositories** for `kabNath`: the profile repository `KabNath`
plus the 11 projects below. No further public project exists, so the README covers the
public work in full.

| Repository | Default branch | Commit audited | License | Status |
|---|---|---|---|---|
| `boussole-assistant-ventes` | `master` | `d81beeb` | MIT | `verified` |
| `vidimus` | `main` | `41e45d5` | Apache-2.0 | `verified` |
| `spec-conformance-agentic` | `main` | `e828cb4` | Apache-2.0 | `verified` |
| `gpu-accelerated-ai-ran-phy-lab` | `main` | `8eff179` | MIT | `verified` |
| `cuda-phy-channel-estimation` | `main` | `5126886` | MIT | `verified` |
| `sionna-link-adaptation-drl` | `main` | `36350dc` | MIT | `verified` |
| `federated-csi-feedback` | `main` | `7119ab4` | MIT | `verified` |
| `Camoe` | `main` | `62c9ad1` | MIT | `verified` |
| `frix-project` | `main` | `f251499` | MIT | `verified` |
| `Market-regime-engine` | `main` | `9366d16` | MIT | `verified` |
| `AI-Capital` | `main` | `37a2691` | `NOASSERTION` | `verified` |

`ris-beamforming-optimizer` and `oran-resource-allocation-xapp` were listed as "in active
development" on the previous README. Neither resolves over `git ls-remote`: **they are not
public repositories.** Status `exclude`; both are gone from the new README.

---

## 3. Live artefacts — functionally tested

A Space reporting `Running` says a container started, not that the application works. Each
Space was therefore inventoried from its own file tree, and two were driven end to end in a
real browser on 21 December 2026. All five are `static` SDK: inference happens in the
reader's browser, there is no hosted GPU endpoint, and nothing is billed by a visit.

| Space | Verified how | What actually works |
|---|---|---|
| [`Boussole-Demo`](https://huggingface.co/spaces/Nathan226/Boussole-Demo) | file inventory | wllama (llama.cpp WASM) + sql.js + a 528 KB SQLite database; four preset questions including a destructive one used as a refusal test; the ~0.99 GB model download sits behind an explicit **Load model** button, so nothing large is fetched on page open |
| [`airan-ofdm-static`](https://huggingface.co/spaces/Nathan226/airan-ofdm-static) | **executed** | Ran the chain live. Five sliders; the page recomputes QPSK → IFFT → cyclic prefix → multipath → AWGN → FFT → LS → MMSE, solving a 64×64 complex system per change. Observed: MMSE gain 3.29 dB, EVM 47.6% → 14.3% (LS) → 13.3% (MMSE). **Its self-check against the Python library matched to ~1e-7, with MSE figures equal to six significant figures.** |
| [`federated-csi-static`](https://huggingface.co/spaces/Nathan226/federated-csi-static) | file inventory | Eight ONNX models — encoder and decoder for centralised, federated-IID, federated-non-IID and local-only — plus ONNX Runtime WASM. Four tabs: run a simulation, compare training methods, stored results, verify against PyTorch. |
| [`camoe-static`](https://huggingface.co/spaces/Nathan226/camoe-static) | file inventory | Three ONNX models (channel-aware, blind, decoy) with ONNX Runtime WASM. Five tabs: route one query, routing maps, batch experiment, channel sweep, stored results. |
| [`frix-static`](https://huggingface.co/spaces/Nathan226/frix-static) | **executed** | Ran the four strategies. 400 book steps simulated in-page; implementation shortfall split into price, fees and adverse selection. Observed: TWAP cheapest at 1.464 bps, SubmitAndLeave dearest at 9.373 bps **while holding the lowest fee** — the decomposition inverts the ranking a fee-only reading would give. |

Every Space ships a `SHA256SUMS` manifest alongside its assets.

| Artefact | Status |
|---|---|
| `Nathan226/Boussole-SQL-1.5B`, `Boussole-Agentic-1.5B`, `Boussole-SQL-1.5B-GGUF` | `verified` (GGUF reported at 2B parameters) |
| `Nathan226/federated-csi-feedback`, `Nathan226/camoe-channel-aware-moe` | `verified`, both tagged feature-extraction |
| `Nathan226/Boussole-Dataset` | `verified`, viewer reports 4.45k rows |
| PyPI `airan-phy-lab`, `federated-csi-feedback`, `camoe`, `frix` — all 0.1.0 | `verified`, author matches |
| PyPI `vidimus` | `exclude` — held by an unrelated project. Fix prepared, see [`VIDIMUS_PACKAGING_AUDIT.md`](VIDIMUS_PACKAGING_AUDIT.md). The profile advertises no `pip install` for Vidimus. |
| PyPI `vidimus-audit` | `exclude` — **not published.** The name was free when last checked (21 December 2026) and the distribution is built and tested, but the release is paused. Nothing in the profile may describe it as installable. |

### Repository health, from the GitHub API

| Repository | Licence | Latest CI run on the default branch | Release |
|---|---|---|---|
| `boussole-assistant-ventes` | MIT | CI — success, 2026-12-21 | — |
| `vidimus` | Apache-2.0 | CI — success, 2026-10-19 | — |
| `spec-conformance-agentic` | Apache-2.0 | ci — success, 2026-12-15 | — |
| `gpu-accelerated-ai-ran-phy-lab` | MIT | tests — success, 2026-12-21 | `v0.1.0` |
| `cuda-phy-channel-estimation` | MIT | tests — success, 2026-12-06 | — |
| `sionna-link-adaptation-drl` | MIT | tests — success, 2026-12-04 | — |
| `federated-csi-feedback` | MIT | tests — success, 2026-12-21 | `v0.1.0` |
| `Camoe` | MIT | tests — success, 2026-12-21 | `v0.1.0` |
| `frix-project` | MIT | CI — success, 2026-12-21 | `v0.1.0` |
| `Market-regime-engine` | MIT | tests — success, 2026-12-06 | — |
| `AI-Capital` | **`NOASSERTION`** | no workflows | — |

Ten of eleven repositories have CI and every latest run on the default branch is green. The
profile does not render a CI badge of its own for any of them: a green badge is a claim
that goes stale silently, and the repositories carry their own.

`AI-Capital` has no licence GitHub can identify and no CI. Neither is stated on the profile.

No GitHub Pages site exists: `git ls-remote --heads` shows no `gh-pages` branch on any
repository, and no repository sets a Pages homepage. The README claims no self-hosted site.

---

## 4. Project results

### Boussole — `boussole-assistant-ventes`

Source: `results/2026-12-19-final/README.md`, final held-out evaluation, 19 December 2026,
139 cases, RTX 4090, synthetic sales data.

| Claim | Exact figure | Status |
|---|---|---|
| SQL adapter task success | 44/139 = 31.65%, Wilson 95% [24.50, 39.79] | `verified` |
| SQL adapter execution accuracy | 44/120 = 36.67%, Wilson 95% [28.58, 45.58] | `verified` |
| Agent episodes with a correct answer | 28/139 = 20.14% | `verified` |
| Agent conditional score | 28/33 = 84.85%, denominator = final answers carrying SQL with a reference query only | `verified`, **must never be stated as overall accuracy** |
| Agent budget exhausted | 92/139 = 66.19% | `verified` |
| Hybrid RAG checks | 6/6 **functional** checks | `verified`, not an accuracy rate |
| Valid output format | 134/139 = 96.40% | `verified` |
| Browser demo scope | GGUF Q4_K_M in WebAssembly, ~0.99 GB one-time download, SQL only — no RAG, no agent | `verified` |
| Deployment evidence | one RTX 4090 under Docker, a local **CPU** `kind` cluster, 33 imported MLflow records, one controlled Prometheus alert, real OTLP traces | `verified`, explicitly **not** production availability |

The README quotes 31.65% and 20.14% with their denominators, names the 84.85% as
conditional, and links the results document. It does not quote the RAG checks as a rate.

### Vidimus — `vidimus`

| Claim | Source | Status |
|---|---|---|
| Hash-chained traces in a Merkle tree; Ed25519-signed attestations; offline verification with issuer key pinning | README, `verifier/index.html`, CLI transcript | `verified` |
| Bootstrap confidence intervals and inter-judge agreement (κ) attached to each metric | README transcript | `verified` |
| Optional EVM on-chain anchoring | README, `[onchain]` extra | `verified` as an implemented option |
| "A signature proves integrity, not identity" | README, *Known limitations* | `verified` — the README carries this limit forward |
| Integrity verification ⇒ truth, security, or regulatory compliance | — | `exclude`. The repository states the opposite; the profile says "integrity, not truth". |
| `pip install vidimus` | See §3 | `exclude` |

### Spec Conformance Agent — `spec-conformance-agentic`

Source: `README.md` and `EVAL.md`, v2, two passes over a 40-item gold set built from a
266-clause TS 38.331 v19.3.0 extract.

| Claim | Exact figure | Status |
|---|---|---|
| Accuracy among committed verdicts | 21/22 = 95.5% Wilson [78, 99] and 22/23 = 95.7% [79, 99] across the two passes | `verified`, small sample, same 40 items both passes |
| Share routed to human review | 18/40 = 45.0% [31, 60] and 17/40 = 42.5% [29, 58] | `verified` |
| Calibration | tranche accuracy + Wilson interval; only the top tranche reaches 10 items (94.2% observed, [78, 99]); below 10 items the row is not calibrated and goes to review | `verified` |
| Gold-set independence | the 40 requirements were visible while the guards were designed | `verified` limitation, stated on the README |
| "Independent evaluation" / radio conformance certification | — | `exclude`. This is document-level review on a self-built benchmark. |
| Terraform + AWS App Runner | `infra/terraform`, OIDC deploy workflow | `verified` as infrastructure-as-code; `exclude` as evidence of a running deployment |

### GPU-Accelerated AI-RAN PHY Lab — `gpu-accelerated-ai-ran-phy-lab`

| Claim | Exact figure | Status |
|---|---|---|
| **133× speedup vs NumPy** | withdrawn by the repository itself | `exclude`. `results/BENCHMARK_DISCREPANCY.md` records two conflicting RTX 4090 records (N=1024: 2.35 ms vs 12.554 ms, 133.6× vs 24.8×) and notes the original CPU baseline was inefficient. |
| Corrected CPU MMSE gain | **+2.4 to +3.9 dB** over the stated SNR sweep, with linear pilot interpolation | `verified` |
| CUDA in CI | GitHub Actions compiles CUDA without a GPU | `verified`; `exclude` as evidence of GPU performance |
| Sionna / link-adaptation records | retained but labelled as lacking hardware or software provenance | `needs-confirmation` — not quoted on the profile |
| PyPI `airan-phy-lab` | published | `verified` |

### CUDA PHY Channel Estimation — `cuda-phy-channel-estimation`

| Claim | Exact figure | Status |
|---|---|---|
| cuBLAS vs naive on the MMSE-apply GEMM | **2.50×** — and only at `N=256, B=4096, complex64, RTX 4090, sm_89, CUDA 12.8, 50 iterations` | `verified` for that configuration only; no generalisation |
| Tiled vs naive | 1.14× | `verified` |
| Numerical agreement with a double-precision CPU reference | all three variants under 1e-3; ~1.7e-7 observed on the 4090 | `verified` |
| Explanation: the 512 KB Wiener matrix and 8 MB batches fit inside the 4090's 72 MB L2, so the naive kernel is L2-served rather than DRAM-bound | README analysis, with the Nsight Compute commands to check it | `verified` as a stated, falsifiable analysis |
| LS→MMSE estimator gain matches the `10·log₁₀(N/L)` bound (9.03 dB for N=64, L=8) | README table, 0–30 dB | `verified` |

### Sionna Link Adaptation DRL — `sionna-link-adaptation-drl`

| Claim | Exact figure | Status |
|---|---|---|
| PPO beats a tuned OLLA | — | `exclude`. The repository's own table shows OLLA ahead at 5, 10, 15 and 20 dB. |
| PPO matches OLLA at 0 dB | 126 ± 113 vs 128 ± 114, 40 episodes per point | `verified` |
| OLLA leads at higher SNR | 5 dB 207 vs 160; 20 dB 642 vs 425 | `verified` |
| PPO beats random across the range | 0 dB 126 vs 58 … 20 dB 425 vs 325 | `verified` |
| Training cost | ~3 min CPU, 180 iterations × 2048 steps | `verified` |
| Sionna backend | **a stub with an integration sketch**; the shipped simulator is the NumPy calibrated-BLER backend | `verified` limitation. The profile says "integration path", never "Sionna-evaluated". |

### Federated CSI Feedback — `federated-csi-feedback`

| Claim | Exact figure | Status |
|---|---|---|
| FedAvg matches centralised (≈ −2 dB NMSE) | — | `exclude`. Superseded by the fair comparison. |
| Centralised leads FedAvg | **0.544 dB NMSE**, 95% bootstrap CI [−0.720, −0.307], four evaluation seeds, one tuning seed, limited grid, both arms tuned on a separate validation split | `verified` |
| Channels | synthetic, not a standardised 3GPP simulator and not measurements | `verified` limitation |
| ONNX browser inference | separate encoder/decoder ONNX with a PyTorch reference self-check | `verified` |

### CAMoE — `Camoe`

Source: `results/CONFIRMATORY_RESULT.md`, run 2026-12-15, seeds 1000–1059, under
`PREREGISTRATION.md` fixed before the first seed.

| Claim | Exact figure | Status |
|---|---|---|
| Channel-aware minus decoy, accuracy | **+3.699 points**, 95% bootstrap CI [+2.163, +5.210], 10 000 resamples; paired *t* = 4.700, p < 0.0001; Wilcoxon W = 368.0, p = 0.0001 | `verified` |
| "A gain of at least 3 points" | — | `exclude`. The lower bound 2.163 sits below the pre-registered SESOI of 3.0, so an effect below practical relevance stays compatible with the data. |
| Communication-cost contrast | inconclusive — interval includes zero | `verified` |
| 60 seeds, no interim analysis | the analysis script refuses a contrast before all 60 seeds; the refusal was exercised at 40 | `verified` |
| A production or LLM mixture-of-experts | — | `exclude`. Small synthetic model, CPU-runnable proof of concept. |

### FRIX — `frix-project`

| Claim | Exact figure | Status |
|---|---|---|
| No evaluated learned strategy beat the selected classical reference on mean implementation shortfall, on the reported BTC and ETH windows | README, *Results and limitations* | `verified` |
| LLM meta-controller evaluated on BTC only | README | `verified` |
| "deep RL significantly worse on ETH (PPO, p = 0.035)" | — | `exclude`. The repository marks the real-data estimates and significance tests **provisional**: the reference was selected on the test set and has not been recomputed under the corrected protocol. |
| "caught four simulator artifacts that faked a ~2 bps edge" | not restated in the current README | `exclude` from the profile; the fee / adverse-selection correction is linked instead |
| Fee columns for passive strategies conflated fees and adverse selection; implementation shortfall unaffected | `results/FEE_ADVERSE_SPLIT.md` | `verified` |

### Market Regime Engine — `Market-regime-engine`

| Claim | Exact figure | Status |
|---|---|---|
| Six-indicator classifier over BULL / NEUTRAL / BEAR / CRISIS with hard crisis gates | `regime_engine/regime.py` | `verified` |
| Strict walk-forward protocol, enforced by a unit test | `regime_engine/backtest.py` | `verified` |
| Walk-forward example, net of frictions | 0 bps: CAGR +0.49%, Sharpe 0.10, maxDD −17.4%; 20 bps: CAGR −0.41%, Sharpe −0.01 | `verified` as the **demo strategy** output on a synthetic series — not an out-of-sample backtest of a real strategy |
| Stress scenarios cut drawdown vs the asset | flash crash −25.8% vs −65.5%; bear grind −16.2% vs −65.6%; vol explosion −18.7% vs −68.9% | `verified` on injected synthetic tapes |
| "the open-sourced production layer of a systematic book" | — | `exclude` as written. The repository calls itself a sanitised extraction containing no proprietary alpha; the profile says "sanitised extraction". |

### AI-Capital — `AI-Capital`

| Claim | Exact figure | Status |
|---|---|---|
| Backtest 2010–2026 on QuantConnect / LEAN | CAGR 12.46%, maxDD −17.1%, Sharpe 0.633, Sortino 0.67, Calmar 0.729, beta vs SPY 0.325 | `verified` as a **backtest**, stated as such by the repository |
| Live paper trading since May 2026 | README and `results/live-screenshots/` | `verified` as paper trading |
| Realised return, assets under management, or any managed capital | — | `exclude`. Nothing of the sort is claimed by the repository and nothing appears on the profile. |
| License | `NOASSERTION` — not a recognised SPDX license | `verified`; the profile does not state a license for this repository. |
| WorldQuant BRAIN "first passing alpha cleared the platform's evaluation thresholds" | previous README | `exclude`. Author confirms only the first platform step was cleared, with no validated alpha. Removed entirely. |

---

## 5. Claims removed from the previous README

| Removed | Reason |
|---|---|
| `133× vs NumPy on an RTX 4090` | Withdrawn by the source repository pending re-measurement. |
| `FedAvg matches centralised (~−2 dB NMSE) and beats local-only by ~2 dB` | Superseded: centralised leads by 0.544 dB [−0.720, −0.307]. |
| `PPO ... matches a tuned OLLA / greedy ... at the lowest BLER` | OLLA leads at 5–20 dB in the repository's own table. |
| `no ML method beats a classical schedule ... deep RL significantly worse (PPO, p = 0.035)` | The null result stands; the p-value and the per-asset significance are provisional. |
| `the open-sourced production layer of a systematic book` | Overstates a sanitised extraction. |
| `first passing alpha cleared the platform's evaluation thresholds` | Not supported. |
| `ris-beamforming-optimizer`, `oran-resource-allocation-xapp` | Not public repositories. |
| `4.00 / 4.00 GPA` | No public source. |
| `8+ IEEE publications` (as a counter) | Replaced by the verified count with named venues and the ORCID link. |
| `github-readme-stats` panels, badge wall, flag emoji for languages | Third-party availability dependency, no evidential value, and flags do not denote languages. |

---

## 6. Standing rules for this README

1. No number appears without its denominator and the link to the document that produced it.
2. A functional check is never written as an accuracy rate.
3. A conditional rate is never written as an overall rate.
4. A compile-time CI check is never written as a performance or security result.
5. Infrastructure-as-code is never written as a running deployment.
6. A synthetic or simulated result is never written as a measurement on real data.
7. A non-significant or inconclusive contrast is reported as inconclusive, never as parity.
8. When a repository withdraws a result, the profile withdraws it in the same commit.

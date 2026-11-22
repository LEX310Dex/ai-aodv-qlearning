<div align="center">

# AI-AODV: Q-Learning Inside a MANET Routing Protocol

**A reinforcement-learning agent embedded in the AODV routing protocol of ns-2. Every node learns, online, whether to forward or drop route requests. In dense networks it cuts route errors, routing overhead and delay.**

![C++](https://img.shields.io/badge/C++-ns--2%20AODV-0f172a?logo=cplusplus&logoColor=00599C)
![RL](https://img.shields.io/badge/Reinforcement%20Learning-Q--learning-0f172a)
![ns-2](https://img.shields.io/badge/ns--2.35-wireless%20simulation-0f172a)
![Python](https://img.shields.io/badge/Python-analysis-0f172a?logo=python&logoColor=fbbf24)
![License](https://img.shields.io/badge/code-MIT-0f172a)
[![CI](https://github.com/LEX310Dex/ai-aodv-qlearning/actions/workflows/ci.yml/badge.svg)](https://github.com/LEX310Dex/ai-aodv-qlearning/actions/workflows/ci.yml)

<img src="results/summary.png" alt="AI-AODV improvement over default AODV for route errors, routing overhead, end-to-end delay and throughput across four topologies" width="100%">

</div>

---

## Overview

Mobile ad-hoc networks (MANETs) have no infrastructure: every node is also a router, and topology changes constantly. **AODV** discovers routes by flooding *route requests* (RREQs) hop by hop. That works in small networks, but in dense ones the flood itself creates congestion, broken routes and wasted airtime.

This project makes that flood **intelligent**. Inside the ns-2 AODV source, a Q-learning agent on each node observes the network state when an RREQ arrives and decides whether to **forward** or **drop** it. Rewards depend on how useful the decision turned out to be. The agent learns online while the simulation runs, with no offline training data.

## How it works

The decision point is `AODV::recvRequest()`, the first thing every node runs when a route request arrives.

```mermaid
flowchart LR
    A[RREQ arrives<br/>at node] --> B[Build state<br/>hop count + link quality + congestion]
    B --> C{Q-learning<br/>ε-greedy}
    C -->|drop| D[Free packet<br/>reward −1]
    C -->|forward| E{Route found?}
    E -->|I am the destination| F[Send RREP<br/>reward +1.0]
    E -->|fresh cached route| G[Send RREP<br/>reward +0.8]
    E -->|no route| H[Re-broadcast RREQ<br/>reward +0.5]
    D & F & G & H --> I[Bellman update<br/>of the Q-table]
```

| Element | Design |
|---|---|
| **State** | `hop_count + 11·link_quality + 100·congestion`. Link quality (2–10) comes from per-neighbour loss-rate bands (<5 %, <10 %, <20 %, <40 %). Congestion is queue length / 100. |
| **Actions** | `0` = forward the RREQ, `1` = drop it |
| **Rewards** | +1.0 replying as destination · +0.8 replying from a cached route · +0.5 forwarding · −1.0 dropping. Additional −1 penalties apply for poor links (<5) and congestion (>0.7). |
| **Learning** | Tabular Q-learning, α = 0.1, γ = 0.9, ε = 0.2 exploration. TTL is adapted to congestion. |

## Project walkthrough

The project was built in three phases, in this order:

| Phase | Folder | What it contains |
|---|---|---|
| **1 · The agent** | [`01-qlearning-agent/`](01-qlearning-agent) | A standalone Q-learning class (`chooseAction`, `updateQ`) whose decisions are aware of link quality and congestion. Annotated with the design reasoning. |
| **2 · The baseline** | [`02-aodv-baseline/`](02-aodv-baseline) | Stock ns-2 AODV (CMU/Monarch). `recvAODV()` dispatches the four AODV message types; `recvRequest()` is the one chosen for intelligence. |
| **3 · Integration** | [`03-ai-aodv/`](03-ai-aodv) | Drop-in replacement for `ns-2.35/aodv/`: the agent is wired into `recvRequest()`, plus link-quality, congestion, network-state and TTL helpers. |
| **Evaluation** | [`simulation/`](simulation), [`results/`](results) | TCL scenario, AWK trace metrics, Python comparison, and 16 comparison charts across 4 topologies. |

## Results

Default AODV and AI-AODV were run on the same scenario script: CBR/UDP traffic over 802.11, random-waypoint mobility, and sizes from 100 nodes on 500×500 m up to **500 nodes on 100×100 m**. Each run lasted 15–30 simulated minutes. The table shows the longest run per topology.

| Topology | Sim time | Route errors | Routing overhead | End-to-end delay | Throughput |
|---|---|---|---|---|---|
| 100×100 m · 100 nodes *(mean of 3 runs)* | 20 min | +53 % ❌ | +25 % ❌ | **−41 %** ✅ | +0.2 % |
| 500×500 m · 100 nodes | 20 min | **−31 %** ✅ | +19 % ❌ | **−28 %** ✅ | +0.1 % |
| 100×100 m · 250 nodes | 30 min | **−14 %** ✅ | **−10 %** ✅ | **−61 %** ✅ | −0.8 % |
| 100×100 m · 500 nodes | 30 min | **−8 %** ✅ | **−15 %** ✅ | **−50 %** ✅ | −2.3 % |

**Takeaways:**
- **Density is where learning pays off.** In the two dense topologies (250 and 500 nodes in 100×100 m), AI-AODV produces fewer route errors, less routing overhead and roughly half the delay, for a throughput cost of at most 2.3 %.
- **Delay improves almost everywhere.** End-to-end delay is lower in every long run, because the agent stops propagating requests that are unlikely to produce a route.
- **Light networks are a trade-off.** With 100 nodes, the agent's exploration adds route errors and overhead that default AODV doesn't have.
- **Learning time matters.** In the 250-node topology, a 15-minute run left AI-AODV worse than AODV on delay, overhead and errors. The same topology at 30 minutes beat it on all three. The agent learns online, so longer runs give it more decisions to learn from.

Raw values: [`results/measurements.csv`](results/measurements.csv) · per-run improvements: [`results/improvement.csv`](results/improvement.csv) · regenerate with `python results/make_summary.py`.

<details>
<summary><b>All comparison charts</b> (16 runs across 4 topologies)</summary>
<br>

| Topology | Charts |
|---|---|
| 100×100 m · 100 nodes | [15 min ×3, 20 min ×3](results/1_100x100_100n) |
| 500×500 m · 100 nodes | [15 min ×2](results/2_500x500_100n) · [20 min](results/2_500x500_100n/20min.png) |
| 100×100 m · 250 nodes | [15 min ×3](results/3_100x100_250n) · [23 min](results/3_100x100_250n/23min.png) · [30 min](results/3_100x100_250n/30min.png) |
| 100×100 m · 500 nodes | [15 min](results/4_100x100_500n/15min.png) · [30 min](results/4_100x100_500n/30min.png) |

<img src="results/4_100x100_500n/30min.png" alt="Original comparison chart for 500 nodes, 30 minutes" width="49%"> <img src="results/3_100x100_250n/30min.png" alt="Original comparison chart for 250 nodes, 30 minutes" width="49%">

</details>

### Measurement notes

- **Metric definitions come from [`simulation/metrics.awk`](simulation/metrics.awk):**
  - route errors = RERR packets received
  - routing overhead = (RREQ + RREP) / all received packets
  - throughput = total kilobits received over the run
- **Throughput labels in the original charts are missing their exponent.** awk prints large values in scientific notation (`1.0094e+07`), and the original regex in `compare.py` kept only `1.0094`. Within each chart both bars share the same exponent, except **500 nodes / 30 min**: there default AODV is `1.0094e+07` and AI-AODV is `9.8667e+06`. The chart therefore shows an inverted 10× gap; the real difference is −2.3 %. The regex is fixed, and the tables above use the corrected values.
- The awk counter labelled *"Total Packet Loss"* is actually received packets minus RREQ/RREP. It is within ±0.4 % for both protocols in every run, so it is left out of the comparison.
- Each configuration is a single simulation on a random topology (node positions come from Tcl's unseeded `rand()`). Run-to-run variation is visible in the three 100-node runs, so read the dense-network results as consistent trends, not exact effect sizes.

## Limitations & next steps

- **Wire up the state features.** `trackPacketTransmission()` is defined but never called, and the per-node queue map isn't filled from ns-2's `PriQueue`. In the evaluated build, link quality therefore stays at its neutral default and congestion at 0, so the agent effectively learns from hop count. Connecting both is the most promising next step.
- **Penalty direction in `chooseAction`.** Bad links and congestion multiply Q-values by 1.5, which raises positive Q-values instead of lowering them. Dividing, or subtracting a penalty, would match the intent.
- **Statistical evaluation.** Fixed seeds, ≥10 runs per configuration and confidence intervals, plus a persisted Q-table across runs so learning can carry over.
- **Richer agents.** Function approximation (DQN) over continuous link and queue features, or multi-agent RL with shared experience between neighbours.

## Reproduce in ns-2

```bash
# ns-allinone-2.35, Linux
cp 03-ai-aodv/{aodv.cc,aodv.h,qlearning.cc,qlearning.h} ns-allinone-2.35/ns-2.35/aodv/
# add aodv/qlearning.o to OBJ_CC in ns-2.35/Makefile.in, then
cd ns-allinone-2.35/ns-2.35 && ./configure && make

ns simulation/scenario.tcl                         # writes out.tr (can reach 1–2 GB)
awk -f simulation/metrics.awk out.tr > AI.txt      # repeat with stock aodv for DEF.txt
python simulation/compare.py                       # edit result_files to point at both
```

Unit-test the agent without ns-2:

```bash
g++ -std=c++17 -I03-ai-aodv tests/test_qlearning.cc 03-ai-aodv/qlearning.cc -o test_qlearning && ./test_qlearning
```

## Project structure

```text
.
├── 01-qlearning-agent/   # phase 1: standalone Q-learning agent (annotated)
├── 02-aodv-baseline/     # phase 2: stock ns-2 AODV, the reference
├── 03-ai-aodv/           # phase 3: AODV with the agent in recvRequest() + agent sources
├── simulation/           # scenario.tcl, metrics.awk, compare.py, plot_evolution.py
├── results/              # 16 comparison charts, measurements.csv, summary chart + script
├── tests/                # agent unit tests (run in CI)
└── docs/presentation.pptx
```

## Team & license

Course project for the *Wireless Networks* module (Computer Systems Engineering; Networks & Telecommunications). **Team:** Walid Slimani, Youcef Belhachmi, Farouk Fahd Ayoub Bensfia, Abdeldjalil Belkacem Affif Hassani.

The project's own code is MIT, see [LICENSE](LICENSE). The `aodv.*` files derive from ns-2's AODV (© 1997–98 Carnegie Mellon University) and keep its BSD-style notice.

<div align="center">
<br>

**Walid Slimani** · AI / ML engineer & AI PhD researcher, ELTE Budapest
[Portfolio](https://walid-slimani.vercel.app) · [LinkedIn](https://www.linkedin.com/in/walidslimani310)

</div>

# 4G EPS and 5GS Procedures Visualizer (PSIM)

PSIM is a web application that replays one day of a mobile phone (UE) in 4G EPS and 5GS networks. It shows each procedure as a sequence diagram. When the user selects a message, PSIM shows the real packet from a trace and the structure in the 3GPP specification. PSIM explains recorded traffic. It is not a network simulator.

The project is in stage 0 (preparation). There is no product code yet.

## Where to find things

Table 1 shows the first documents to read. The documents are in Vietnamese.

**Table 1 - Main documents**

| Question | Document |
|---|---|
| What do we build, and why this way? | `docs/architecture/SAD-PSIM-001/` |
| How do we implement it with Claude Code? | `docs/design/IMP-PSIM-001/` |
| What is the next step? | `docs/plans/` |
| Which names and code rules do we use? | `docs/standards/` |
| Where do we not follow a rule, and why? | `docs/exceptions/` |

If two documents in Table 1 give different names, the PSIM profile in `docs/standards/` is correct.

## Risk profile

The risk profile of this project is **Exposed** (Common Coding Convention, chapter 9). PSIM reads files from outside and can hold personal data of subscribers. Do not put these items in the repository:

- real network traces, or subscriber identities from real networks
- keys, passwords and tokens
- files or copied text of 3GPP specifications

## Licence

The GNU GPL version 3 in `tools/nas-decipher/LICENSE` applies only to the directory `tools/nas-decipher/`. The other parts of the repository have no licence yet, so all rights are reserved.

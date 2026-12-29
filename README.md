# 4G EPS and 5GS Procedures Visualizer (PSIM)

PSIM is a web application that replays one day of a mobile phone (UE) in 4G EPS and 5GS networks. It shows each procedure as a sequence diagram. When the user selects a message, PSIM shows the real packet from a trace and the structure in the 3GPP specification. PSIM explains recorded traffic. It is not a network simulator.

The project is in stage 1 (R0, the walking skeleton). The packages are empty frames now. `docs/plans/STATUS.md` shows the state of each work package.

## Where to find things

Table 1 shows the first documents to read. The documents are in Vietnamese.

**Table 1 - Main documents**

| Question | Document |
|---|---|
| What do we build, and why this way? | `docs/architecture/SAD-PSIM-001/` |
| How do we implement it with Claude Code? | `docs/design/IMP-PSIM-001/` |
| What is the next step? | `docs/plans/`, first `STATUS.md` |
| Which names and code rules do we use? | `docs/standards/` |
| Where do we not follow a rule, and why? | `docs/exceptions/` |

If two documents in Table 1 give different names, the PSIM profile in `docs/standards/` is correct.

## Development

You need `uv`, `make`, Git and Node.js 26. `uv` installs Python 3.14. Table 2 shows the first commands.

**Table 2 - First commands**

| Command | Purpose |
|---|---|
| `make setup` | Install the locked packages and the Git hooks |
| `make check` | Run format, lint, types, import rules, unit tests and the checks of the web application |
| `make web-preview` | Build the web application and serve it with the example 4g/3a on port 4173 |
| `make up`, `make down` | Start and stop PSIM in containers, http://localhost:8080 |
| `make e2e` | Run the smoke test on the PSIM that `make up` started |
| `make e2e-viewer` | Test the web application in a browser, on the packs of `make lab-evidence` |
| `make help` | Show all commands that work today |
| `tools/cloud/setup_cloud_environment.sh` | Rebuild the environment in a Claude Code cloud session |

The commands in Table 2 are the same ones that the CI runs. A command of a later work package stops with an error that names the package. Development of R0 happens in cloud sessions; `docs/exceptions/EXC-013_Cloud_Development_Environment.md` gives the reason and the limits.

## Risk profile

The risk profile of this project is **Exposed** (Common Coding Convention, chapter 9). PSIM reads files from outside and can hold personal data of subscribers. Do not put these items in the repository:

- real network traces, or subscriber identities from real networks
- keys, passwords and tokens
- files or copied text of 3GPP specifications

## Licence

The GNU GPL version 2 (only) in `tools/nas-decipher/LICENSE` applies only to the directory `tools/nas-decipher/`. The other parts of the repository have no licence yet, so all rights are reserved.

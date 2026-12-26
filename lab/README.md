# Lab 4G and lab 5GS

This directory has the configuration of two lab networks, and scripts to run them. The lab makes the traces for the tests of PSIM. All identities and keys are sample values; there is no data of real subscribers. The recipe comes from `SAD-PSIM-001`, appendix Z.4.

## What is in the lab

Table 1 shows the parts of each lab. The scripts in `images/` build the first three images from the source code of a fixed tag and commit. The programs are not part of PSIM, and PSIM does not distribute them.

**Table 1 - Parts of the two labs**

| Part | Lab 4G (`4g/`) | Lab 5GS (`5g/`) |
|---|---|---|
| Core network | Open5GS 2.8.0: MME, HSS, PCRF, S-GW, SMF and UPF | Open5GS 2.8.0: AMF, SMF, UPF, AUSF, UDM, UDR, PCF, NRF, NSSF, BSF |
| RAN and UE | srsRAN 4G 26.10: srsENB and srsUE, joined with ZeroMQ | UERANSIM 3.4.0: gNB and UE |
| Subscriber database | MongoDB 8.0.40 | MongoDB 8.0.40 |
| Captured interfaces | S1-MME, S11, S5, S6a, Gx, Sx, S1-U | N2, N4, SBI, N3 |
| Bridge to capture | `br-lab4g` | `br-lab5g` |

Table 1 shows that the two labs use the same core software. Each network function has its own container and IP address, so a trace shows clearly which node sent a message.

Figure 1 shows the networks of a lab. The capture service listens only on the core network, so that each packet is in the trace one time.

```mermaid
flowchart LR
  UE["UE"] ---|"radio network, simulated"| RAN["eNB or gNB"]
  RAN ---|"core network"| CORE["Core network functions"]
  CORE ---|"data network"| DN["Host dn"]
  CAP["capture: dumpcap"] -.-|"listens"| CORE
```

**Figure 1 - Networks of a lab**

As Figure 1 shows, the UE reaches the host `dn` through the core network. A ping from the UE to `dn` proves that the user plane works.

## Run a lab

You need Linux on x86-64, Docker with Compose 2.33 or newer, and a kernel with SCTP and TUN. If the kernel has no SCTP, use the next section.

```bash
lab/images/build_images.sh          # one time
lab/run_lab.sh 4g /tmp/lab-4g       # or 5g
```

The script starts the capture, then the core network, then the UE. It does the variants 1a, 3a, 4a and 2a in that order, and checks each one. The output directory gets the trace, its SHA-256, the logs, and `actions.txt` with the time of each action. The script returns 0 only if all the checks pass.

To stop after variant 3a, set `LAB_STOP_AFTER=3a`. The trace then has the name `lab-<4g|5g>-3a.pcapng`. The traces in `test/golden/lab/` come from this command.

## Run a lab without SCTP in the kernel

The cloud machine of Claude Code has a kernel without SCTP, and it cannot load modules or start a virtual machine with KVM. S1-MME and N2 need SCTP. For such a machine, `cloud/` builds a User-Mode Linux kernel with SCTP. It is a normal program, and it runs the same Compose files in a guest.

```bash
lab/cloud/build_uml.sh              # one time for each machine
lab/cloud/run_uml.sh 5g /tmp/lab-5g # or 4g
```

Set `LAB_BUILD_CA` to the CA file if a proxy ends TLS, as on the cloud machine (`~/.ccr/ca-bundle.crt`). `build_uml.sh` needs `flex`, `bison` and `bc`.

Table 2 shows the results of 2026-12-25 on a machine with 4 cores and 15 GB of memory. The times include the start of the guest.

**Table 2 - Results on the cloud machine**

| Lab | Result | Time | Ping from the UE |
|---|---|---|---|
| 5GS | 1a, 1b, 3a, 4a and 2a pass | about 3 minutes | 5 to 60 ms |
| 4G | 1a, 3a, 4a and 2a pass | about 5 minutes | about 1 s |

Table 2 shows that both labs work, but the simulated 4G radio is about 50 times slower than real time. The order and the content of the messages are correct. Do not use the time between messages of a 4G trace from User-Mode Linux as an example of a real network.

## Settings that are important for the traces

- **NAS has no ciphering.** EEA0 and NEA0 are first in the lists of the MME and the AMF. Integrity protection is on.
- **SBI has no TLS**, and the network functions call each other directly. The default of Open5GS sends each call through an SCP, and then each message is in the trace two times.
- **S6a and Gx use SCTP**, port 3868. This is the first choice of freeDiameter.
- **The gNB has one change from the source.** UERANSIM has no inactivity timer, so the command `ue-release` starts variant 3a. Its cause is `user-inactivity` here, and `unspecified` in the original program. The tag of the image ends with `-psim1`.
- **The eNB releases an idle UE after 10 seconds**, or after 1 second of radio time in User-Mode Linux (`LAB_ENB_INACTIVITY_MS`).

These settings match the simple mode of `IMP-PSIM-001`, table 26. To test the decryption of NAS, put EEA2 or NEA2 first in the lists.

# Lab 4G and lab 5GS

This directory has the configuration of two lab networks, and scripts to run them. The lab makes the traces for the tests of PSIM. All identities and keys are sample values; there is no data of real subscribers. The recipe comes from `SAD-PSIM-001`, appendix Z.4.

## What is in the lab

Table 1 shows the parts of each lab. The scripts in `images/` build the images of the core network, the RAN and the UE from the source code of a fixed tag and commit. The programs are not part of PSIM, and PSIM does not distribute them.

**Table 1 - Parts of the two labs**

| Part | Lab 4G (`4g/`) | Lab 5GS (`5g/`) |
|---|---|---|
| Core network | Open5GS 2.8.0: MME, HSS, PCRF, S-GW, SMF and UPF | Open5GS 2.8.0: AMF, SMF, UPF, AUSF, UDM, UDR, PCF, NRF, NSSF, BSF |
| RAN and UE | srsRAN 4G 26.10: srsENB and srsUE, joined with ZeroMQ | UERANSIM 3.4.0: gNB and UE. For `6a` and `8a`, PacketRusher 2.0.0: two gNBs and the UE |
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

The script starts the capture, then the core network, then the UE. `LAB_SCENARIO` says what the UE does after that. The output directory gets the trace `lab-<4g|5g>-<scenario>.pcapng`, its SHA-256, the logs, the configuration of the run, and `actions.txt` with the time of each action. The script returns 0 only if all the checks pass.

Table 2 lists the scenarios. Each trace starts before the core network does, so it also has the steps before the variant.

**Table 2 - Scenarios of `run_lab.sh`**

| `LAB_SCENARIO` | What the UE does | Trace in `test/golden/` |
|---|---|---|
| `1a` | Registers. On 5GS there is no PDU session | `lab/<4g\|5g>/1a/` |
| `1b` | Registers, then sets up a PDU session (5GS only) | `lab/5g/1b/` |
| `2a` | Registers, pings, and leaves the network | `lab/<4g\|5g>/2a/` |
| `3a` | Registers, pings, and goes idle | `lab/<4g\|5g>/3a/` |
| `4a` | The same as `3a`, then a ping from the idle UE | `lab/<4g\|5g>/4a/` |
| `5a` | The same as `3a`, then the periodic timer expires | `lab/<4g\|5g>/5a/` |
| `6a` | Registers, pings, and moves to a second eNB or gNB while it is connected | `lab/<4g\|5g>/6a/` |
| `8a` | The same as `6a`, but the second cell is in another tracking area | `lab/<4g\|5g>/8a/` |
| `9a` | Registers, pings, goes idle, and moves to a cell in another tracking area | `lab/<4g\|5g>/9a/` |
| `10a` | Registers and pings; then the operator removes the UE at the MME or the AMF | `lab/<4g\|5g>/10a/` |
| `11a` | Registers and goes off; then it registers at a second AMF with its old 5G-GUTI. On 4G this scenario fails, refer to `test/golden/COVERAGE.md` | `lab/5g/11a/` |
| `multi` | Three UEs register at almost the same time; one goes idle and comes back; another one leaves | `long/<4g\|5g>/three-ues/` |
| `nas-ciphered` | 1a, 3a, 4a and 2a, with EEA2 or NEA2 | `long/<4g\|5g>/nas-ciphered/` |
| `sbi-tls` | 1a, 3a, 4a and 2a, with TLS on the SBI (5GS only) | `long/5g/sbi-tls/` |
| `long` | 1a, 3a, 4a, 3a, 5a, 4a and 2a with one UE | `long/<4g\|5g>/one-ue/` |
| `all` (default) | 1a, 3a, 4a and 2a, as a test of the lab | None |

As Table 2 shows, one trace has one variant to test, and only `long` has several. For `5a` and `long`, `LAB_PERIODIC_S` sets T3412 or T3512, because nobody waits 9 minutes for a periodic update. For example:

```bash
LAB_SCENARIO=5a lab/run_lab.sh 5g /tmp/lab-5g-5a
```

## Run a lab without SCTP in the kernel

The cloud machine of Claude Code has a kernel without SCTP, and it cannot load modules or start a virtual machine with KVM. S1-MME and N2 need SCTP. For such a machine, `cloud/` builds a User-Mode Linux kernel with SCTP. It is a normal program, and it runs the same Compose files in a guest.

```bash
lab/cloud/build_uml.sh              # one time for each machine
lab/cloud/run_uml.sh 5g /tmp/lab-5g # or 4g
```

Set `LAB_BUILD_CA` to the CA file if a proxy ends TLS, as on the cloud machine (`~/.ccr/ca-bundle.crt`). `build_uml.sh` needs `flex`, `bison` and `bc`. The disk of the guest holds the images: after a change of an image, delete `~/.cache/psim-lab/disk.img` and run `build_uml.sh` again.

Table 3 shows the results of 2026-12-25 on a machine with 4 cores and 15 GB of memory. The times include the start of the guest.

**Table 3 - Results on the cloud machine**

| Lab | Result | Time | Ping from the UE |
|---|---|---|---|
| 5GS | 1a, 1b, 3a, 4a and 2a pass | about 3 minutes | 5 to 60 ms |
| 4G | 1a, 3a, 4a and 2a pass | about 5 minutes | about 1 s |

Table 3 shows that both labs work, but the simulated 4G radio is about 50 times slower than real time. The order and the content of the messages are correct. Do not use the time between messages of a 4G trace from User-Mode Linux as an example of a real network.

## Settings that are important for the traces

- **NAS has no ciphering.** EEA0 and NEA0 are first in the lists of the MME and the AMF. Integrity protection is on.
- **SBI has no TLS**, and the network functions call each other directly. The default of Open5GS sends each call through an SCP, and then each message is in the trace two times.
- **S6a and Gx use SCTP**, port 3868. This is the first choice of freeDiameter.
- **The gNB has one change from the source.** UERANSIM has no inactivity timer, so the command `ue-release` starts variant 3a. Its cause is `user-inactivity` here, and `unspecified` in the original program. The tag of the image ends with `-psim1`.
- **srsRAN 4G has two changes from the source.** One is in srsUE, and one in srsENB. The original srsUE has no Tracking Area Update. The patch `images/srsran-4g/tracking-area-update.patch` adds it: when T3412 expires, and when the tracking area of the cell is not in the TAI list. The same patch changes srsENB: the original drops a NAS message that comes just before the release of the UE, and then the UE never gets the Accept. The tag of the image ends with `-psim2`.
- **The eNB releases an idle UE after 10 seconds**, or after 1 second of radio time in User-Mode Linux (`LAB_ENB_INACTIVITY_MS`).
- **Open5GS has one change from the source.** It has no operator command that removes a UE. The patch `images/open5gs/operator-detach.patch` adds one to the MME and the AMF for `10a`: when the file `/tmp/psim-deregister` exists, the node starts the procedure for each connected UE. The code of Open5GS makes the messages. The tag of the image ends with `-psim1`.
- **On 4G, the scenarios `6a`, `8a` and `9a` have two eNBs**, from `4g/compose.two-enb.yaml`. The cells are on one frequency. The ZeroMQ radio connects one transmitter to one receiver, so the small program `images/srsran-4g/mix_cells.c` adds the signals of the two cells for the UE, and gives the signal of the UE to both eNBs. The script moves the UE with the eNB command `cell_gain`: it makes one cell weaker and the other stronger. The eNBs have no X2 connection, so each handover goes through the MME. For `8a` and `9a`, the second cell is in tracking area 8.
- **On 5GS, `6a` and `8a` use PacketRusher**, from `5g/compose.packetrusher.yaml`, because UERANSIM has no handover. One program has the UE and the two gNBs, and it has no radio, so a command starts the handover through the AMF. PacketRusher does not send Uplink RAN Status Transfer. It also has no registration of the type mobility: the patch `images/packetrusher/mobility-update.patch` adds it for `8a`, and gives gNB 2 its own tracking area.
- **On 5GS, `9a` and `11a` have two gNBs of UERANSIM**, from `5g/compose.two-gnb.yaml`. The UE and the gNBs talk over UDP. The script takes a gNB out of range with a wrong entry in the neighbour table of the UE.
- **The scenario `11a` has two core nodes.** On 5GS, `5g/compose.two-amf.yaml` adds AMF 2, with its own AMF Set ID and tracking area. On 4G, `4g/compose.two-mme.yaml` adds MME 2, and a timer of srsUE detaches the UE and attaches it again. The MME of Open5GS has no S10 interface, so MME 2 cannot ask MME 1 for the context, and the script returns an error.
- **The scenario `multi` has three subscribers**, `001010000000001` to `001010000000003`. On 5GS they share one gNB. On 4G each UE has its own eNB, because the simulated radio of srsRAN connects one eNB to one UE.
- **The scenario `sbi-tls` uses TLS for each SBI connection.** `5g/make_certificates.sh` makes a CA and the certificates for one run. Each server writes its secrets to a file, with the Open5GS option `sslkeylogfile`, and the script joins the files to `lab-5g-sbi-tls.keys`. The SMF does not use TLS 1.3, so the trace has TLS 1.2 and TLS 1.3.

These settings match the simple mode of `IMP-PSIM-001`, table 26. The scenarios `nas-ciphered` and `sbi-tls` change them to test the decryption.

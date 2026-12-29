# Licences of the third parties

This directory helps a legal review of the release. It is a technical list and not a legal opinion.

- `SUMMARY.tsv` has one line for each package in each image: component, package, version, and the licence that the package itself declares. `NOASSERTION` means that the package declares none in a form that the tool can read. The same data, with more detail, is in `sbom/`.
- One directory for each image has the licence texts that the image holds, at the same paths as in the image. `psim-web` has the texts of the JavaScript packages in the web application, which `psim-proxy` serves.
- `GPL-2.0.txt` is the text for Wireshark, which `psim-worker` holds and runs as a separate program. The project does not change its source. The address and the hash of that source are in `sbom/psim-worker.spdx.json`, package `wireshark`.

Some packages do not bring their text along: the packages of Alpine Linux and the Go modules in `psim-proxy`, the Go modules in `postgres`, and most Java libraries in `psim-keycloak`. For them, only `SUMMARY.tsv` and `sbom/` name the licence.

The images hold programs with the licences GPL and LGPL. Before somebody gives a release to another organization, the legal department must confirm how to supply the source code (SAD-PSIM-001, section B.6.4).

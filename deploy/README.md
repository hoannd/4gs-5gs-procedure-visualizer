# Deployment of PSIM

This directory has the images and the Compose files. This page tells how to put PSIM on a server that has Docker but no Internet, such as staging. Until PSIM has a login (R1), use such a server only in a closed network and only with lab traces; the API refuses real traces.

The Docker server must use the image store of containerd: `docker info --format '{{.DriverStatus}}'` then shows `io.containerd.snapshotter.v1`. A new installation of Docker 29 does; an older one needs `"features": {"containerd-snapshotter": true}` in `/etc/docker/daemon.json`. Without it, Docker cannot find a loaded image by its digest.

Table 1 lists the steps. Do them in order; the last column tells where.

**Table 1 - Installation of a server**

| Step | Command | Where |
|---|---|---|
| 1. Build the kit | `make staging-kit` | Developer machine |
| 2. Copy the directory `.data/staging-kit` | For example `scp -r` | Developer machine |
| 3. Check the copy | `sha256sum -c SHA256SUMS` | Server, in the kit |
| 4. Load the images | `docker load --input images.tar` | Server, in the kit |
| 5. Make the installation | `sudo ./install.sh /srv/psim images.env <host name>` | Server, in the kit |
| 6. Copy the content | `sudo cp -R publish/. /srv/psim/data/publish/` | Server, in the kit |
| 7. Start | `sudo docker compose --env-file /srv/psim/psim.env up --detach --wait` | Server, in the kit |
| 8. Test | `PSIM_E2E_URL=https://<host name> make e2e` | Developer machine |

Table 1 also works for an update: `install.sh` keeps the data, the secrets and the settings, and changes only the names of the images. The certificate from step 5 is signed by itself and ends after 90 days. Replace `secrets/tls_certificate` and `secrets/tls_key` in `/srv/psim` by those of the organization.

The settings of an installation are in `psim.env`. Each variable with a default in `compose/compose.yaml` can be set there, for example `PSIM_WORKER_MEMORY` on a server with less than 24 GB. `make test-staging` runs steps 3 to 8 on a simulated server.

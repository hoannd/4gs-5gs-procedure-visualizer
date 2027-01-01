# Deployment of PSIM

This page tells how to put a release of PSIM on a server that has Docker but no Internet, such as staging. Use it only with lab traces: the API refuses real traces until work package R1-24a.

## The release bundle

`make bundle RELEASE=<version>` builds the bundle on a developer machine. `make staging-kit` builds a draft with the same layout in `.data/staging-kit`, for tests. Table 1 lists what is in the bundle. Read `manifest.json` first: it names the commit, the pinned versions, the digest of each image and the hash of each file.

**Table 1 - Content of the release bundle**

| Path | Content |
|---|---|
| `manifest.json`, `CHECKSUMS.sha256` | What the bundle holds, and the file for `sha256sum -c` |
| `images/` | One archive for each image: `psim-api`, `psim-worker`, `psim-proxy`, `postgres`, and the optional `psim-keycloak` |
| `compose/` | `compose.yaml`, and `compose.keycloak.yaml` for the optional OIDC server |
| `env/` | `psim.env.example` with the settings, and `images.env` with the names of the images |
| `content/` | The content for a new installation |
| `sbom/` | The components of each image and of the web application, in the format SPDX 2.3 |
| `licenses/` | The licence texts and one table of all licences, see `licenses/README.md` |
| `pylock.toml` | The Python libraries (PEP 751) |
| `guides/` | The runbooks in Vietnamese: GUIDE-PSIM-001 for a first installation, GUIDE-PSIM-002 for a restoration, GUIDE-PSIM-003 for the staging server |
| `scripts/` | `setup_server.sh` for all steps in one command. It uses `prepare_server.sh`, `preflight.sh`, `install.sh`, `upgrade.sh`, `smoke.sh`, `schedule_backup.sh` and `add_user.sh`. `restore.sh` is for a lost server |

Table 1 shows that the server needs nothing else but Docker. `psim-agent` joins the images in R3.

## One command for an Ubuntu server

On a new server with Ubuntu 24.04, `setup_server.sh` does all steps of the next section. It installs Docker, starts PSIM with Keycloak, adds the first user, and lets systemd make a backup each night:

```bash
sudo ./scripts/setup_server.sh --host <host name> --admin-network <network> --user <login>
```

Three points about the script:

- A server without Internet also needs `--packages <directory>`, with the Docker of Ubuntu. `make docker-packages` makes this directory on a machine with Internet.
- A second run keeps the data and the settings. In the bundle of a newer release, the same command is the upgrade. It also shows the new content to the viewers; `--keep-content` prevents that.
- The worker gets the memory of the server minus 6 GB, and at most 24 GB, unless `psim.env` has a value.

GUIDE-PSIM-003 has the same work step by step, in Vietnamese. To add a person later, run `add_user.sh <directory> <login> <role> [role ...]`. It prints a first password, which the person must change.

## First installation

This section is for another Linux, or for a person who wants to see each step.

The Docker server must use the image store of containerd: `docker info --format '{{.DriverStatus}}'` then shows `io.containerd.snapshotter.v1`. A new installation of Docker 29 does; an older one needs `"features": {"containerd-snapshotter": true}` in `/etc/docker/daemon.json`. Without it, Docker cannot find a loaded image by its digest.

Table 2 lists the steps. Do them in order, on the server, in the directory of the bundle.

**Table 2 - First installation of a server**

| Step | Command |
|---|---|
| 1. Check the copy | `sha256sum -c CHECKSUMS.sha256` |
| 2. Check the server | `sudo ./scripts/preflight.sh /srv/psim` |
| 3. Load the images | `for file in images/*.tar; do sudo docker load --input "$file"; done` |
| 4. Make the installation | `sudo ./scripts/install.sh /srv/psim <host name>` |
| 5. Change the settings | Edit `/srv/psim/psim.env`, for example `PSIM_WORKER_MEMORY` on a server with less than 24 GB |
| 6. Start | `sudo docker compose --env-file /srv/psim/psim.env up --detach --wait` |
| 7. Test on the server | `sudo ./scripts/smoke.sh /srv/psim` |
| 8. Test with a browser | `PSIM_E2E_URL=https://<host name> PSIM_E2E_PASSWORD_FILE= make e2e`, on a developer machine |

The tests of step 8 that send a trace need the test users of `tools/deploy/add_test_identities.sh`, so they skip on a real server. `make test-staging` runs all of them.

After step 4 of Table 2, `/srv/psim` has its own copy of the Compose files, so the daily commands need only `psim.env`. The certificate from step 4 is signed by itself and ends after 90 days. Replace `secrets/tls_certificate` and `secrets/tls_key` in `/srv/psim` by those of the organization.

## Login

The API answers only a person with a token of an OIDC server, and by default the proxy also gives the published packs only to a person who logged in and has a role. Table 3 shows the two values of `PSIM_VIEWER_LOGIN` in `psim.env`. Start PSIM again after a change.

**Table 3 - Who may read the published packs**

| Value | Who reads | Use it when |
|---|---|---|
| `required`, the default | A person with a role of PSIM | A pack comes from a real network, or you do not know |
| `open` | Everybody who reaches the server | All packs come from lab traces |

With `required` from Table 3 and no OIDC server, nobody can read the packs, and `install.sh` tells you so. A server of release 0.1 has no login: before its upgrade, choose Keycloak or `open`.

Use the Keycloak of the release for now. An OIDC server of the organization has its settings in `psim.env`, `PSIM_OIDC_ISSUER` and the three after it, but the container of the API has no way out of the server and cannot get its public keys yet (ADR-PSIM-027, table 4).

## Keycloak

Keycloak is for an organization that has no OIDC server. Add `--keycloak` to step 4 of Table 2, or run `install.sh --keycloak /srv/psim` later and start again. Keycloak then has its own database in `postgres` and answers below `https://<host name>/auth/`.

The user `psim-admin` has the password in `/srv/psim/secrets/keycloak_admin_password`. Nobody can open the administration until `PSIM_ADMIN_NETWORK` in `psim.env` names the network of the administrators.

The realm `psim` is there after the first start, without users. Make them in the administration, and give each one the roles it needs: open the user, then `Role mapping`, and take the client roles of `psim-api`. The value `raw` is not a role but the separate permission for raw packs. Keycloak loads this realm only once, so your changes stay after an upgrade; the release notes tell when a new version needs a change by hand.

## Upgrade and the way back

In the directory of the new bundle, do step 1 of Table 2, then run `sudo ./scripts/upgrade.sh /srv/psim`. The script lets the worker end its job, saves the databases and the settings in `/srv/psim/backup/`, then changes the images, migrates the database and runs `smoke.sh`. Traces, packs, secrets, settings and the published content stay. This copy is not the daily backup of the last section: it does not hold the files in `data/`.

When the upgrade fails, the script writes the command that goes back, `upgrade.sh --back <saved state> /srv/psim`. It needs the old images, so keep them on the server until the new version is accepted. All changes in the databases after the upgrade are lost.

To publish the content of a bundle on a server that has content already, run `sudo ./scripts/install.sh --content content /srv/psim`. It replaces the list of the packs, so do not use it on a server that published packs itself.

A server that published packs itself keeps them. Copy the new build next to the old ones, and then activate it. `<revision>` is the name of the directory in `content/scenario/`:

```bash
sudo cp -r content/scenario/<revision> /srv/psim/data/publish/scenario/
sudo cp -r content/spec/<revision> /srv/psim/data/publish/spec/
sudo docker compose --env-file /srv/psim/psim.env exec worker psim content activate <revision> --by=<name>
```

The command checks all files of the build first, and the viewers see the new content when they load the page again. To go back, activate the older revision.

## Published packs

A custodian sends the bindings of an instance to a reviewer. The approval makes a pack, and `psim publish` shows it to the viewers. A variant can have many packs. Table 4 shows the commands for this, in the order of the work. Run each one with `sudo docker compose --env-file /srv/psim/psim.env exec worker` in front.

**Table 4 - Commands for the published packs**

| Command | Result |
|---|---|
| `psim review submit <instance> --content-rev=<build> --by=<name>` | The bindings wait for a reviewer, and `psim bind` does not change them |
| `psim review show <instance> --content-rev=<build>` | The eight questions, the facts for each one, and the steps to confirm |
| `psim review return <instance> --content-rev=<build> --comment=<text> --by=<name>` | The bindings go back to the custodian |
| `psim review approve <instance> --content-rev=<build> --check=<question> --confirm=<step> --by=<name>` | The pack is closed, and its ID is the output. Repeat `--check` for all eight questions |
| `psim review approve <instance> ... --privacy-profile=raw --reason=<text> --by=<name>` | The pack keeps the real identifiers. Nobody can publish it |
| `psim publish <pack> --by=<name>` | The viewers see the pack. Options: `--label` and `--make-default` |
| `psim pack list` | One line for each pack: variant, pack, default, status, outcome, privacy profile, content, label |
| `psim pack set-default <pack> --by=<name>` | The variant shows this pack first |
| `psim pack withdraw <pack> --reason=<text> --by=<name>` | The pack leaves the server. The Evidence Store keeps its copy, and an older pack that it had replaced comes back |

After a withdrawal from Table 4, read the last line of the output: it names the pack that the variant shows now. The withdrawn pack cannot be published again. Its bindings can go to a new review, which makes a new pack.

One account approves, publishes and withdraws the packs. PSIM keeps the first account that does this, and refuses a second one, also when the OIDC server gives it the role `reviewer`. Three points about this rule:

- `psim reviewer show` prints the account. Write the login name of the OIDC server after `--by`, so that the commands and the web application see one person.
- `psim reviewer change <login> --reason=<text> --by=<name>` gives the place to another account, and the older one loses it.
- With `PSIM_FOUR_EYES=on` in `psim.env`, many accounts can approve, but nobody can approve a pack that they prepared. Run `docker compose up` again after a change of the setting.

A `raw` pack stays in `data/packs/`. Only the API gives it out, to a reviewer whose account has the permission `raw`, and to the custodians of its trace. The audit log has the reason for each `raw` pack, and an event for each time that a person opens one. To end such a pack, run `psim review return`.

`psim review approve` replaces each identifier of a subscriber with a false one, and stops when a real one stays in a message, a name or a reason. `psim publish` does the same check on the label. A server of an older release can have packs with the privacy profile `raw`. The web application does not open them, and `psim publish` stops until they are gone:

1. Run `psim pack list` and note each pack that is `raw`.
2. Run `psim pack withdraw <pack> --reason=<text> --by=<name>` for each one. An older `raw` pack can come back, so look at the list again.
3. Send the bindings of each withdrawn pack to a new review, and publish the new pack.

The false values of a trace come from its secret in `data/keys/pseudonyms/`. When that file is lost and the trace has packs, `psim review approve` stops, and so does `psim publish` with a label. Then run `psim key renew-pseudonyms <trace> --reason=<text>`: the next packs of the trace get other false values than its older ones. A trace that still has its secret keeps it.

To delete a trace for ever, run `psim trace purge <trace> --reason=<text> --by=<name>`. The command first shows the keys and the packs that go, and asks before it deletes anything. Only three things stay: the published packs with false values, the audit log, and one line in the catalog that says `purged`. Four things to know before you answer yes:

- Nobody can undo this, and PSIM does not take the same packets again.
- The command stops when a job of the trace runs. Wait for its end, and run the command again.
- When the command stops in the middle, run the same command again. It continues.
- The daily backups keep the trace until they are too old, 12 months by default. After you restore an old backup, delete the trace again.

## Accounts and limits of the API

PSIM has three accounts in PostgreSQL, and `install.sh` makes their passwords in `secrets/`. The owner `psim` runs the migrations, the dumps and a restoration. The accounts `psim_api` and `psim_worker` are for the two programs, and neither can change or delete an event of the audit log. The service `migrate` sets their passwords and their rights at each start. So after you replace the file `database_password_api` or `database_password_worker`, run `docker compose up` again with `--force-recreate`.

The API protects the server with four limits:

- One person can send 200 requests at once, and then 20 in each second. For new jobs, the numbers are 30 at once, and then one in two seconds. More requests get the status 429 and the time to wait.
- When less than 10 percent of the disk is free, the API takes no new trace, and answers with the status 507. Waiting does not help: make space first.
- The worker deletes an upload that got no data for 24 hours. An upload that a waiting job needs stays.
- A client can send the header `Idempotency-Key` with a request for a job. The same request with the same key then gives the same job, also after a lost answer.

These limits count in the memory of one process, so do not start a second container of the API.

## A copy for a computer without a network

`psim pack export` writes the content that the viewers see now, and its packs, into one ZIP file. A person unpacks it on another computer and runs `start.py`, which needs Python 3.8 or newer; the `README.md` in the file tells how. Make the file in the data directory, which is `/srv/psim/data/` on the server, and move it away from there:

```bash
sudo docker compose --env-file /srv/psim/psim.env exec worker psim pack export /data/portable/psim.zip --by=<name>
sudo mv /srv/psim/data/portable/psim.zip .
```

Table 5 shows the options. Without them, the file has all packs that no newer pack replaced.

**Table 5 - Options of `psim pack export`**

| Option | Result |
|---|---|
| `--pack <pack>` | Only this pack goes along. Repeat the option for more packs |
| `--without-spec` | The tab Spec has the name of the message, the clause and a link, but not the IEs |

Use `--without-spec` of Table 5 for a file that leaves the organization, because the question about the copyright of the 3GPP content is open. The command refuses a pack with real values. Only the reviewer can run it, and the audit log keeps the names of the packs in each file. It cannot take back a file: a pack that you withdraw later stays in the copies. The names of the people who prepared and approved a pack are in the file too.

## Daily backup

One command saves the databases, the traces and the packs. The next section tells how to restore them. Do that once on another server before you count on the backup.

First give the backups their own disk. The directory must exist, and the account of PSIM must own it:

```bash
sudo install -d -m 0700 -o 10001 -g 10001 /mnt/backup/psim
echo PSIM_BACKUP_DIR=/mnt/backup/psim | sudo tee --append /srv/psim/psim.env
```

Without this setting, the backups go to `/srv/psim/daily-backup/`. That is on the disk of the data, so one broken disk takes both, and the command warns you each time.

Then let the server run the command each night. On a server with systemd, run `sudo ./scripts/schedule_backup.sh /srv/psim`. On another one, use for example this file `/etc/cron.d/psim-backup`:

```text
0 2 * * * root docker compose --env-file /srv/psim/psim.env run --rm backup
```

Table 6 shows what is in the directory after a run.

**Table 6 - The directory of the backups**

| Path | Content |
|---|---|
| `backups/<name>/record.json` | The record: the times, each file with its SHA-256, the end of the audit log, and the list of the packs that the viewers saw |
| `backups/<name>/psim.dump`, `keycloak.dump` | All data of the two databases. The second one has the users and roles of Keycloak, and is there only with Keycloak |
| `files/vault/`, `files/packs/` | One copy of each file, which all backups share. A run copies only the new files |
| `waiting/` | The dumps of a run that has not ended |

Do not delete a file of Table 6 by hand. The command keeps the newest backup of each of the last 30 days and 12 months that have one, and deletes the others with the files that no backup needs. `PSIM_RETENTION_BACKUP_DAYS` and `PSIM_RETENTION_BACKUP_MONTHS` in `psim.env` change the two numbers.

Each run prints one line: the name of the backup, and the number and the hash of the last event in the audit log. Send this line and `record.json` to a place that the administrator of the server cannot change, such as the log server of the organization. Only a copy outside shows later that somebody wrote the audit log again. When the command ends with code 1, read its last lines. A line that starts with `look at this:` names a problem that a person must look at, and that backup is still complete. Other errors mean that there is no new backup.

A backup that does not run is easy to miss. When 26 hours pass without a new one, the worker writes an error into its log each hour. A person reads that line only when some system looks at the log, so let the monitoring of the organization run this command too. It prints the age, and ends with code 1 when the last backup is too old:

```bash
sudo docker compose --env-file /srv/psim/psim.env exec -T worker psim backup-age
```

The backup has real traces and packs with real values, and nothing in it is encrypted. So the disk must be encrypted, and only the people who may read the server may read it. Four things are not in the backup:

- `data/keys/`: import the TLS key logs again. The secrets of the false values must not be in a backup, so a restored server gives other false values to the new packs of an old trace.
- `data/evidence/` and `data/publish/`: PSIM makes them again from the traces, the packs and the content. Only the list of the packs, with their labels, is in `record.json`.
- `psim.env` and `secrets/`: keep `psim.env` with the files of your deployment. New passwords are fine for a new server, except the one of `psim-admin`: a restored Keycloak keeps the old one.
- The release bundle: keep the bundle of each version that made a pack.

## Restoration

`restore.sh` brings a backup to an **empty** server. The runbook `guides/GUIDE-PSIM-002` has all steps, the meaning of each message, and the work that remains after it. In short, do steps 1 to 4 of Table 2 on the new server with the **same host name** as the old one, set `PSIM_BACKUP_DIR`, and then run:

```bash
sudo ./scripts/restore.sh --anchor <seq>:<hash> /srv/psim
```

The anchor is the number and the hash from the copy outside the server. The script checks each file against its SHA-256, loads the databases, compares the audit log with the anchors, shows the published packs again, and starts PSIM. It never replaces a database that has data of PSIM. When it finds a fault, it prints `look at this:` and does not start PSIM. After a repair, run it with `--check --backup <name>`.

## How this page is tested

`make test-setup` runs `setup_server.sh` two times on a simulated Ubuntu without Internet. `make test-staging` does the other steps of this page, except the restoration and the copy for a computer without a network, on a simulated server without Internet. `make test-restore` makes a backup on one simulated server, removes it, and restores the backup on a second one. Both take `BUNDLE=<directory>` for a bundle that is there already.

#!/bin/sh
# Let systemd make a backup of an installation each night at 02:00. A server
# that was off at that time makes it after its next start.
#
# Usage: schedule_backup.sh <directory of the installation>
set -eu

if [ $# -ne 1 ]; then
  echo "usage: $0 <directory of the installation>" >&2
  exit 2
fi
settings="$(realpath "$1")/psim.env"
docker="$(command -v docker)"
cat > /etc/systemd/system/psim-backup.service << UNIT
[Unit]
Description=Backup of PSIM
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
ExecStart=$docker compose --env-file $settings run --rm -T backup
UNIT
cat > /etc/systemd/system/psim-backup.timer << 'UNIT'
[Unit]
Description=Backup of PSIM each night

[Timer]
OnCalendar=*-*-* 02:00:00
Persistent=true

[Install]
WantedBy=timers.target
UNIT
systemctl daemon-reload
systemctl enable --now psim-backup.timer
echo "the next backup: $(systemctl show --property NextElapseUSecRealtime \
  --value psim-backup.timer)"

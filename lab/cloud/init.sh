#!/bin/bash
# PID 1 of the User-Mode Linux guest. It starts Docker, does one job, and
# stops the guest. The parameters come from the kernel command line:
#   lab_job=4g|5g : run lab/run_lab.sh; the output goes to /host/out
# lab_repo and lab_out are host directories, mounted with hostfs.
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin HOME=/root
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t devtmpfs devtmpfs /dev 2> /dev/null
mkdir -p /dev/pts /dev/shm /dev/net /host/repo /host/out
mount -t devpts devpts /dev/pts
mount -t tmpfs tmpfs /dev/shm
mount -t tmpfs tmpfs /run
mount -t tmpfs tmpfs /tmp
mount -t cgroup2 cgroup2 /sys/fs/cgroup
[ -c /dev/net/tun ] || mknod /dev/net/tun c 10 200
ln -sfn /proc/self/fd /dev/fd
mount -o remount,rw /
hostname psim-lab
ip link set lo up

# shellcheck disable=SC2013  # the command line is a list of words
for word in $(cat /proc/cmdline); do
  case $word in lab_*=*) export "${word?}" ;; esac
done
: "${lab_repo:?}" "${lab_out:?}" "${lab_job:?}"
mount -t hostfs -o "$lab_repo" none /host/repo
mount -t hostfs -o "$lab_out" none /host/out

status=1
# srsENB counts time in radio frames, and the radio is about 50 times slower
# than real time here. One second of radio time is about 50 seconds.
export LAB_ENB_INACTIVITY_MS=1000
# The UE counts T3412 in radio time too, so 2 seconds are about 100 seconds.
if [ "$lab_job" = 4g ]; then export LAB_PERIODIC_S=2; fi
export LAB_SCENARIO="${lab_scenario:-all}"
exec > >(tee -a /host/out/console.log) 2>&1
dockerd > /host/out/dockerd.log 2>&1 &
for _ in $(seq 120); do
  docker info > /dev/null 2>&1 && break
  sleep 1
done
if docker info > /dev/null 2>&1; then
  /host/repo/lab/run_lab.sh "$lab_job" /host/out
  status=$?
else
  echo "lab-init: dockerd did not start, see dockerd.log" >&2
fi
echo "$status" > /host/out/status
pkill dockerd
for _ in $(seq 20); do pgrep dockerd > /dev/null || break; sleep 1; done
sync
umount -r / 2> /dev/null
echo o > /proc/sysrq-trigger
sleep 60

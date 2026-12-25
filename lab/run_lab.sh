#!/usr/bin/env bash
# shellcheck disable=SC2329  # wait_for and the trap call the functions
#
# Run one lab from the start to the end, and check it.
# Usage: run_lab.sh <4g|5g> <output directory>
#
# Procedures, in order: 1a (attach or registration), 3a (release to idle),
# 4a (service request) and 2a (detach). The output directory gets the trace,
# the logs, and actions.txt with the time of each action.
# LAB_STOP_AFTER=3a: stop after 3a. The trace is then lab-<4g|5g>-3a.pcapng.
# LAB_INTERNET_TARGET: also ping this address, as a report and not as a check.
set -euo pipefail

if [[ $# -ne 2 || ! $1 =~ ^(4g|5g)$ ]]; then
  echo "Usage: run_lab.sh <4g|5g> <output directory>" >&2
  exit 2
fi
gen=$1
stop_after=${LAB_STOP_AFTER:-2a}
if [[ ! $stop_after =~ ^(2a|3a)$ ]]; then
  echo "LAB_STOP_AFTER must be 2a or 3a" >&2
  exit 2
fi
mkdir -p "$2"
LAB_OUT="$(cd "$2" && pwd)"
export LAB_OUT
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
trace="lab-$gen.pcapng"
compose=(docker compose -f "$here/$gen/compose.yaml" --profile ue)

if [[ $gen == 4g ]]; then
  dn=10.40.1.100 tun=tun_srsue
  ran_ready='mme:eNB-S1 accepted' idle_log='mme:Number of eNB-UEs is now 0'
  detach_log='mme:Detach request'
  protocols='s1ap gtpv2 diameter pfcp'
else
  dn=10.50.1.100 tun=uesimtun0
  ran_ready='gnb:NG Setup procedure is successful'
  idle_log='amf:UE Context Release \[Action:2\]'
  detach_log='amf:Deregistration request'
  protocols='ngap pfcp http2'
fi

note() { printf '%s %s\n' "$(date -u +%FT%T.%3NZ)" "$*" | tee -a "$LAB_OUT/actions.txt"; }

save_logs() { "${compose[@]}" logs --no-color --timestamps > "$LAB_OUT/compose.log" 2>&1 || true; }

finish() {
  local status=$?
  save_logs
  "${compose[@]}" down --volumes --timeout 5 > /dev/null 2>&1 || true
  if ((status)); then note "FAILED"; else note "PASSED"; fi
  exit "$status"
}
trap finish EXIT

# wait_for <seconds> <description> <command...>
wait_for() {
  local limit=$((SECONDS + $1)) what=$2
  shift 2
  until "$@" > /dev/null 2>&1; do
    if ((SECONDS >= limit)); then
      note "timeout: $what"
      return 1
    fi
    sleep 1
  done
  note "ok: $what"
}

# has_log <service>:<pattern>. grep reads to the end: "grep -q" stops early,
# and then "docker compose logs" fails and pipefail gives a wrong result.
has_log() { "${compose[@]}" logs --no-color "${1%%:*}" 2>&1 | grep -- "${1#*:}" > /dev/null; }
has_address() { [[ "$("${compose[@]}" exec -T ue ip -4 addr show "$tun")" == *inet* ]]; }
ue_ping() { "${compose[@]}" exec -T ue ping -I "$tun" -W 5 "$@"; }

rm -f "$LAB_OUT/actions.txt" "$LAB_OUT/$trace"
note "start the capture, then the core network and the RAN"
docker compose -f "$here/$gen/compose.yaml" up -d
wait_for 120 "RAN connected to the core" has_log "$ran_ready"

note "1a: start the UE"
"${compose[@]}" up -d ue
wait_for 180 "UE has an IP address on $tun" has_address

note "ping the data network from the UE"
ue_ping -c 4 "$dn" | tee "$LAB_OUT/ping.txt"
if [[ -n "${LAB_INTERNET_TARGET:-}" ]]; then
  ue_ping -c 3 "$LAB_INTERNET_TARGET" | tee "$LAB_OUT/ping_internet.txt" || true
fi

if [[ $gen == 4g ]]; then
  note "3a: no traffic; the eNB starts S1 Release after its inactivity timer"
else
  note "3a: the gNB asks for the release of the UE context"
  # The gNB numbers its UEs from 1.
  "${compose[@]}" exec -T gnb sh -c \
    'nr-cli "$(nr-cli --dump | head -n 1)" --exec "ue-release 1"'
fi
wait_for 240 "UE idle" has_log "$idle_log"

if [[ $stop_after == 2a ]]; then
  note "4a: ping from the idle UE"
  ue_ping -c 4 "$dn" | tee "$LAB_OUT/ping_from_idle.txt"

  note "2a: detach the UE"
  if [[ $gen == 4g ]]; then
    "${compose[@]}" stop ue
  else
    # After "deregister normal", the UE registers again. After "switch-off" it
    # stops, so nr-cli can lose its connection: the log shows the result.
    "${compose[@]}" exec -T ue \
      nr-cli imsi-001010000000001 --exec "deregister switch-off" || true
  fi
  wait_for 60 "detach complete" has_log "$detach_log"
fi
sleep 3

note "stop the capture"
"${compose[@]}" stop capture
if [[ $stop_after == 3a ]]; then
  mv "$LAB_OUT/$trace" "$LAB_OUT/lab-$gen-3a.pcapng"
  trace="lab-$gen-3a.pcapng"
fi
chmod a+r "$LAB_OUT/$trace"
(cd "$LAB_OUT" && sha256sum "$trace") | tee "$LAB_OUT/$trace.sha256"

decode_as=()
if [[ $gen == 5g ]]; then decode_as=(-d "tcp.port==7777,http2"); fi
missing=0
for protocol in $protocols; do
  count="$(docker run --rm -v "$LAB_OUT:/out:ro" psim-lab/capture:0.1.0 \
    tshark -r "/out/$trace" "${decode_as[@]}" -Y "$protocol" 2> /dev/null | wc -l)"
  note "packets with $protocol: $count"
  ((count > 0)) || missing=1
done
exit "$missing"

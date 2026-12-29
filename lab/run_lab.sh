#!/usr/bin/env bash
# shellcheck disable=SC2329  # wait_for and the trap call the functions
#
# Run one lab from the start to the end of a scenario, and check it.
# Usage: run_lab.sh <4g|5g> <output directory>
#
# LAB_SCENARIO is the variant that the trace must show, or a chain of variants:
#   1a, 2a, 3a, 4a, 5a, and 1b for 5GS: the UE does the steps before the
#   variant, then the variant, and the capture stops.
#   all (default): 1a, 3a, 4a and 2a, as a test of the lab.
#   6a, 8a, 9a (4g only): the lab has two eNBs, and the UE moves to the second.
#   long: one UE that does 1a, 3a, 4a, 3a, 5a, 4a and 2a.
#   multi: three UEs at the same time. UE 2 goes idle and comes back, and UE 3
#   leaves, while the others have traffic.
#   nas-ciphered: the chain of "all", with EEA2 or NEA2 for the NAS.
#   sbi-tls (5g only): the chain of "all", with TLS on the SBI and a key log.
# The output directory gets the trace lab-<4g|5g>-<scenario>.pcapng, the logs,
# the configuration, and actions.txt with the time of each action.
# LAB_PERIODIC_S: T3412 or T3512 in seconds, for 5a and long. An even number.
# LAB_INTERNET_TARGET: also ping this address, as a report and not as a check.
set -euo pipefail

usage() {
  echo "Usage: [LAB_SCENARIO=<name>] run_lab.sh <4g|5g> <output directory>" >&2
  exit 2
}
[[ $# -eq 2 && $1 =~ ^(4g|5g)$ ]] || usage
gen=$1
scenario=${LAB_SCENARIO:-all}
case "$gen/$scenario" in
  ?g/1a | ?g/2a | ?g/3a | ?g/4a | ?g/5a | ?g/all | ?g/long | ?g/multi | ?g/nas-ciphered | 5g/sbi-tls | 5g/1b | 4g/[689]a) ;;
  *)
    echo "run_lab.sh: no scenario $scenario for $gen" >&2
    usage
    ;;
esac
mkdir -p "$2"
LAB_OUT="$(cd "$2" && pwd)"
LAB_CONFIG="$LAB_OUT/config"
export LAB_OUT LAB_CONFIG
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
capture="lab-$gen.pcapng"
trace="lab-$gen-$scenario.pcapng"
files=(-f "$here/$gen/compose.yaml")
# The number of eNBs that connect to the MME, minus 1.
other_enbs=0
attach_limit=180
if [[ $scenario == [689]a ]]; then
  files+=(-f "$here/$gen/compose.two-enb.yaml")
  other_enbs=1 attach_limit=300
fi
if [[ $scenario == multi ]]; then
  export LAB_UES=3
  if [[ $gen == 4g ]]; then
    files+=(-f "$here/4g/compose.multi-ue.yaml")
    other_enbs=2
  fi
fi
if [[ $scenario == sbi-tls ]]; then files+=(-f "$here/5g/compose.tls.yaml"); fi
compose=(docker compose "${files[@]}" --profile ue)
supi=imsi-001010000000001

if [[ $gen == 4g ]]; then
  dn=10.40.1.100 tun=tun_srsue
  ran_ready='mme:eNB-S1 accepted' idle_log='mme:Number of eNB-UEs is now 0'
  detach_log='mme:Detach request'
  # With three UEs: one of them goes idle.
  other_idle_log='mme:Number of eNB-UEs is now 2'
  # Two contexts during the handover, then one.
  release_log='mme:Number of eNB-UEs is now 1'
  periodic_log='mme:Tracking area update request' timer_file=mme.yaml
  protocols='s1ap gtpv2 diameter pfcp'
else
  dn=10.50.1.100 tun=uesimtun0
  ran_ready='gnb:NG Setup procedure is successful'
  idle_log='amf:UE Context Release \[Action:2\]'
  detach_log='amf:Deregistration request'
  periodic_log='ue:Periodic Registration.* is successful' timer_file=amf.yaml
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

# count_log <service>:<pattern>. The number of log lines with the pattern.
count_log() { "${compose[@]}" logs --no-color "${1%%:*}" 2>&1 | grep -c -- "${1#*:}" || true; }
# has_log <service>:<pattern> [<number>]: more lines than this number.
has_log() { (($(count_log "$1") > ${2:-0})); }
has_address() { [[ "$("${compose[@]}" exec -T ue ip -4 addr show "$tun")" == *inet* ]]; }
ue_ping() { "${compose[@]}" exec -T ue ping -W 5 -I "$tun" "$@"; }
ue_command() { "${compose[@]}" exec -T ue nr-cli "$supi" --exec "$1"; }
gnb_command() {
  # shellcheck disable=SC2016  # the shell in the container expands it
  "${compose[@]}" exec -T gnb sh -c \
    'nr-cli "$(nr-cli --dump | head -n 1)" --exec "$1"' sh "$1"
}

# Each function below is one step of a scenario.

register() {
  note "1a: start the UE"
  "${compose[@]}" up -d ue
  if [[ $scenario == 1a || $scenario == 1b ]] && [[ $gen == 5g ]]; then
    wait_for 180 "UE is registered" has_log 'ue:Initial Registration is successful'
  else
    wait_for "$attach_limit" "UE has an IP address on $tun" has_address
  fi
}

establish_session() {
  note "1b: the UE asks for a PDU session"
  ue_command "ps-establish IPv4 --sst 1 --dnn internet"
  wait_for 60 "UE has an IP address on $tun" has_address
}

ping_out() {
  note "ping the data network from the UE"
  ue_ping -c 4 "$dn" | tee -a "$LAB_OUT/ping.txt"
}

# release_at_gnb: the gNB asks the AMF to release the UE. UERANSIM has no
# inactivity timer. The gNB numbers its UEs from 1, and a UE that comes back is
# a new one.
release_at_gnb() {
  local id
  id="$(gnb_command ue-list | grep -o 'ue-id: [0-9]*' | tail -n 1)"
  gnb_command "ue-release ${id##* }"
}

go_idle() {
  local before
  before=$(count_log "$idle_log")
  if [[ $gen == 4g ]]; then
    note "3a: no traffic; the eNB starts S1 Release after its inactivity timer"
  else
    note "3a: the gNB asks for the release of the UE context"
    release_at_gnb
  fi
  wait_for 240 "UE idle" has_log "$idle_log" "$before"
}

request_service() {
  # srsUE drops the packets that come while it connects. With the simulated
  # radio of 4G that takes some seconds, so the packets come more slowly.
  local options=(-c 4)
  if [[ $gen == 4g ]]; then
    sleep 3
    options=(-c 6 -i 4 -W 30)
  fi
  note "4a: ping from the idle UE"
  ue_ping "${options[@]}" "$dn" | tee -a "$LAB_OUT/ping_from_idle.txt"
}

update_periodically() {
  local requests releases
  requests=$(count_log "$periodic_log")
  releases=$(count_log "$idle_log")
  note "5a: no traffic; the periodic timer of the UE expires"
  wait_for 600 "UE sent the periodic update" has_log "$periodic_log" "$requests"
  if [[ $gen == 5g ]]; then
    # The UE of UERANSIM always sets "follow-on request pending", so the AMF
    # keeps the connection.
    note "the gNB asks for the release of the UE context, the end of 5a"
    release_at_gnb
  fi
  wait_for 240 "UE idle again" has_log "$idle_log" "$releases"
}

# set_cell_gain <1|2> <dB>: the strength of the cell of one eNB.
set_cell_gain() {
  local services=(enb enb2)
  # shellcheck disable=SC2016  # the shell in the container expands it
  "${compose[@]}" exec -T "${services[$1 - 1]}" \
    sh -c 'echo "$1" > /tmp/commands' sh "cell_gain $1 $2"
}

move_connected() {
  local released ping_id
  released=$(count_log "$release_log")
  # With traffic, the eNB does not release the UE.
  ue_ping -i 0.5 "$dn" > "$LAB_OUT/ping_handover.txt" 2>&1 &
  ping_id=$!
  sleep 2
  note "$scenario: cell 1 gets weaker and cell 2 stronger; the UE is connected"
  # A small difference: the UE must still read the command of cell 1.
  set_cell_gain 2 0
  set_cell_gain 1 -5
  wait_for 600 "the UE is in cell 2" has_log 'ue:HO successful'
  wait_for 60 "eNB 1 released the UE" has_log "$release_log" "$released"
  if [[ $scenario == 8a ]]; then
    wait_for 300 "UE sent the update" has_log "$periodic_log"
  fi
  kill "$ping_id" 2> /dev/null || true
}

move_idle() {
  local releases
  releases=$(count_log "$idle_log")
  note "9a: cell 1 goes away and cell 2 gets stronger; the UE is idle"
  set_cell_gain 2 0
  set_cell_gain 1 -80
  wait_for 600 "UE sent the update" has_log "$periodic_log"
  wait_for 240 "UE idle again" has_log "$idle_log" "$releases"
}

# The functions for several UEs. Each one takes the number of the UE, 1 to 3.
# On 4G, each UE has a container. On 5GS, one container has all UEs.

ue_service() { if [[ $gen == 5g || $1 == 1 ]]; then echo ue; else echo "ue$1"; fi; }

# The interface to ping from. On 5GS it is the address in the PDU session.
ue_source() {
  if [[ $gen == 4g ]]; then
    echo "$tun"
  else
    "${compose[@]}" exec -T ue nr-cli "imsi-00101000000000$1" --exec ps-list \
      | grep -oE '10\.46\.[0-9]+\.[0-9]+' | head -n 1
  fi
}
one_ue_ping() {
  local ue=$1 source
  shift
  source="$(ue_source "$ue")"
  [[ -n $source ]] || return 1
  "${compose[@]}" exec -T "$(ue_service "$ue")" ping -I "$source" -W 5 "$@" "$dn"
}
one_ue_is_up() { one_ue_ping "$1" -c 1; }
is_idle() {
  [[ "$("${compose[@]}" exec -T ue nr-cli "imsi-00101000000000$1" \
    --exec status)" == *CM-IDLE* ]]
}

# find_gnb_id <UE>: the number that the gNB gives to this UE. The AMF writes
# the identifiers of the N2 connection on the line before the SUCI.
find_gnb_id() {
  local ran_id
  ran_id="$("${compose[@]}" logs --no-color amf 2>&1 \
    | grep -B 1 "\[suci-.*-000000000$1\] Unknown UE by SUCI" \
    | sed -n 's/.*RAN_UE_NGAP_ID\[\([0-9]*\)\].*/\1/p' | tail -n 1)"
  gnb_command ue-list | grep -B 1 "ran-ngap-id: $ran_id\$" \
    | sed -n 's/.*ue-id: \([0-9]*\).*/\1/p'
}

run_three_ues() {
  local ue before pings=()
  note "1a: start UE 1, UE 2 and UE 3 together"
  if [[ $gen == 4g ]]; then "${compose[@]}" up -d ue ue2 ue3; else "${compose[@]}" up -d ue; fi
  for ue in 1 2 3; do
    wait_for 600 "UE $ue has an IP address and gets a ping" one_ue_is_up "$ue"
    if ((ue != 2)); then
      one_ue_ping "$ue" -i 2 > "$LAB_OUT/ping_ue$ue.txt" 2>&1 &
      pings[ue]=$!
    fi
  done
  if [[ $gen == 4g ]]; then
    before=$(count_log "$other_idle_log")
    note "3a: no traffic of UE 2; eNB 2 starts S1 Release after its inactivity timer"
    wait_for 600 "UE 2 idle" has_log "$other_idle_log" "$before"
  else
    note "3a: the gNB asks for the release of the context of UE 2"
    gnb_command "ue-release $(find_gnb_id 2)"
    wait_for 60 "UE 2 idle" is_idle 2
  fi
  sleep 3
  note "4a: ping from the idle UE 2"
  one_ue_ping 2 -c 6 -i 4 -W 30 | tee "$LAB_OUT/ping_ue2.txt"
  kill "${pings[3]}" 2> /dev/null || true
  before=$(count_log "$detach_log")
  note "2a: detach UE 3"
  if [[ $gen == 4g ]]; then
    "${compose[@]}" stop ue3
  else
    "${compose[@]}" exec -T ue nr-cli imsi-001010000000003 --exec "deregister disable-5g"
  fi
  wait_for 60 "detach complete" has_log "$detach_log" "$before"
  one_ue_ping 2 -c 2
  kill "${pings[1]}" 2> /dev/null || true
}

# detach <cause for UERANSIM>
detach() {
  note "2a: detach the UE"
  if [[ $gen == 4g ]]; then
    "${compose[@]}" stop ue
  else
    # After "normal", the UE registers again. After "disable-5g" it waits for
    # the accept and stays off. After "switch-off" it stops at once, so nr-cli
    # can lose its connection: the log shows the result.
    ue_command "deregister $1" || true
  fi
  wait_for 60 "detach complete" has_log "$detach_log"
}

rm -rf "${LAB_CONFIG:?}"
rm -f "$LAB_OUT"/{actions.txt,ping.txt,ping_from_idle.txt,"$capture","$trace"}
cp -R "$here/$gen/config" "$LAB_CONFIG"
if [[ $scenario == 5a || $scenario == long ]]; then
  # These timers have a step of 2 seconds.
  period=${LAB_PERIODIC_S:-30}
  sed -i -E "s/(t3[45]12: \{value: )540/\1$period/" "$LAB_CONFIG/$timer_file"
  grep -q "t3[45]12: {value: $period}" "$LAB_CONFIG/$timer_file"
fi
if [[ $gen == 5g && $scenario =~ ^1[ab]$ ]]; then
  # No PDU session at the start, so that 1a and 1b are separate.
  sed -i -z -E 's/\nsessions:\n(-[^\n]*\n|  [^\n]*\n)+/\nsessions: []\n/' "$LAB_CONFIG/ue.yaml"
  grep -q '^sessions: \[\]$' "$LAB_CONFIG/ue.yaml"
fi

if [[ $scenario == [89]a ]]; then
  # Cell 2 is in another tracking area. Open5GS makes one TAI list from each key
  # "tai". With a second key, the UE must send an update when it goes to cell 2.
  sed -i 's/tac = 0x0007;/tac = 0x0008;/' "$LAB_CONFIG/two-enb/cell2.conf"
  sed -i -E '/^      tac: 7 /a\  tai:\n    - plmn_id: {mcc: "001", mnc: "01"}\n      tac: 8' "$LAB_CONFIG/mme.yaml"
  grep -q '^      tac: 8$' "$LAB_CONFIG/mme.yaml"
fi

if [[ $scenario == nas-ciphered ]]; then
  # The core network takes the first algorithm that the UE has.
  sed -i -E 's/(ciphering_order: )\[([EN]EA)0, .*\]/\1[\22, \21, \20]/' "$LAB_CONFIG/$timer_file"
  grep -qE 'ciphering_order: \[[EN]EA2,' "$LAB_CONFIG/$timer_file"
fi
if [[ $scenario == sbi-tls ]]; then
  mkdir -p "$LAB_CONFIG/tls" "$LAB_OUT/keylog"
  rm -f "$LAB_OUT"/keylog/*
  docker run --rm --entrypoint sh -v "$LAB_CONFIG:/etc/lab" -v "$here/5g:/lab:ro" \
    mongo:8.0.40 /lab/make_certificates.sh /etc/lab/tls
  for nf in amf ausf bsf nrf nssf pcf smf udm udr; do
    # The server line of the SBI is the one with port 7777.
    sed -i -E -e 's,http://10\.50\.0\.10:,https://nrf.psim.test:,' \
      -e "s/address: [0-9.]+, port: 7777/address: $nf.psim.test, port: 7777/" \
      -e "0,/^  sbi:\$/s||  default:\n    tls:\n      server: {scheme: https, private_key: /etc/lab/tls/$nf.key, cert: /etc/lab/tls/$nf.crt, sslkeylogfile: /keylog/$nf.keys}\n      client: {scheme: https, cacert: /etc/lab/tls/ca.crt}\n  sbi:|" \
      "$LAB_CONFIG/$nf.yaml"
    grep -q 'sslkeylogfile' "$LAB_CONFIG/$nf.yaml"
  done
fi

trap finish EXIT
note "start the capture, then the core network and the RAN"
docker compose "${files[@]}" up -d
wait_for 120 "RAN connected to the core" has_log "$ran_ready" "$other_enbs"

if ((other_enbs)); then set_cell_gain 2 -12; fi
if [[ $scenario != multi ]]; then register; fi
case $scenario in
  1a) ;;
  1b)
    establish_session
    ;;
  2a)
    ping_out
    detach disable-5g
    ;;
  3a)
    ping_out
    go_idle
    ;;
  4a)
    ping_out
    go_idle
    request_service
    ;;
  5a)
    ping_out
    go_idle
    update_periodically
    ;;
  6a | 8a)
    ping_out
    move_connected
    ;;
  9a)
    ping_out
    go_idle
    move_idle
    ;;
  multi)
    run_three_ues
    ;;
  all | nas-ciphered | sbi-tls)
    ping_out
    if [[ -n "${LAB_INTERNET_TARGET:-}" ]]; then
      ue_ping -c 3 "$LAB_INTERNET_TARGET" | tee "$LAB_OUT/ping_internet.txt" || true
    fi
    go_idle
    request_service
    detach switch-off
    ;;
  long)
    ping_out
    go_idle
    request_service
    go_idle
    update_periodically
    request_service
    detach switch-off
    ;;
esac
sleep 3

note "stop the capture"
"${compose[@]}" stop capture
mv "$LAB_OUT/$capture" "$LAB_OUT/$trace"
chmod a+r "$LAB_OUT/$trace"
(cd "$LAB_OUT" && sha256sum "$trace") | tee "$LAB_OUT/$trace.sha256"

decode_as=()
if [[ $gen == 5g ]]; then decode_as=(-d "tcp.port==7777,http2"); fi
if [[ $scenario == sbi-tls ]]; then
  cat "$LAB_OUT"/keylog/*.keys > "$LAB_OUT/lab-5g-sbi-tls.keys"
  decode_as=(-d "tcp.port==7777,tls" -o "tls.keylog_file:/out/lab-5g-sbi-tls.keys")
fi
missing=0
for protocol in $protocols; do
  count="$(docker run --rm -v "$LAB_OUT:/out:ro" psim-lab/capture:0.1.0 \
    tshark -r "/out/$trace" "${decode_as[@]}" -Y "$protocol" 2> /dev/null | wc -l)"
  note "packets with $protocol: $count"
  ((count > 0)) || missing=1
done
exit "$missing"

#!/bin/sh
# Start srsUE and srsENB once, so that FFTW measures its plans and srsRAN keeps
# them in $HOME/.srsran_fftwisdom. Without this file each start of srsUE needs
# about 25 seconds, and does not finish at all in User-Mode Linux.
set -eu
cd "$(mktemp -d)"
touch empty.conf

# run_until <text> <seconds> <command...>
run_until() {
  text=$1 limit=$2
  shift 2
  # The programs read commands from stdin and stop at its end.
  sleep "$limit" | "$@" > log 2>&1 &
  for _ in $(seq "$limit"); do
    if grep -q "$text" log; then break; fi
    sleep 1
  done
  grep "$text" log || { cat log; exit 1; }
  pkill -INT -x "$(basename "$1")"
  for _ in $(seq 10); do
    pgrep -x "$(basename "$1")" > /dev/null || break
    sleep 1
  done
}

run_until "Attaching UE" 180 srsue empty.conf --rf.device_name=zmq \
  --rf.device_args=tx_port=tcp://127.0.0.1:2001,rx_port=tcp://127.0.0.1:2000,base_srate=1.92e6 \
  --log.filename=stdout
run_until "Setting frequency" 60 srsenb empty.conf --rf.device_name=zmq \
  --rf.device_args=tx_port=tcp://127.0.0.1:2000,rx_port=tcp://127.0.0.1:2001,base_srate=1.92e6 \
  --enb.n_prb=6 --enb.gtp_bind_addr=127.0.0.1 \
  --enb.s1c_bind_addr=127.0.0.1 --enb_files.sib_config=/etc/srsran/sib.conf \
  --enb_files.rr_config=/etc/srsran/rr.conf \
  --enb_files.rb_config=/etc/srsran/rb.conf --log.filename=stdout
test -s "$HOME/.srsran_fftwisdom"

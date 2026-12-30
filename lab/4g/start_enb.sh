#!/bin/sh
# Start one srsENB of the lab with two eNBs.
# Usage: start_enb.sh <configuration file> <file with the cell>
# srsENB reads commands such as "cell_gain" from its standard input. Here that
# is a named pipe, so that run_lab.sh can write a command to it.
set -eu
sed '/^cell_list =/,$d' /etc/srsran/rr.conf > /tmp/rr.conf
cat "$2" >> /tmp/rr.conf
rm -f /tmp/commands
mkfifo /tmp/commands
exec 3<> /tmp/commands
exec srsenb "$1" --enb_files.rr_config=/tmp/rr.conf \
  --expert.rrc_inactivity_timer="${LAB_ENB_INACTIVITY_MS:-10000}" <&3

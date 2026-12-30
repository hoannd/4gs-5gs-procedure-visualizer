#!/bin/sh
# Start the UE of UERANSIM. LAB_HIDDEN_GNBS lists the gNBs that are out of the
# range of the UE at the start; set_gnb_range in run_lab.sh changes that later.
# A wrong MAC address loses the packets on the simulated radio link, and the UE
# program gets no error.
set -eu
for address in ${LAB_HIDDEN_GNBS:-}; do
  ip neigh replace "$address" lladdr 02:00:00:00:00:01 dev eth0 nud permanent
done
exec nr-ue -c /etc/lab/ue.yaml

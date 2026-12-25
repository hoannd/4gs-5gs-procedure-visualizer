#!/bin/sh
# Start the UPF with a TUN device for the UE pool.
# Usage: start_upf.sh <UE gateway/prefix> <UE pool> <data network>
set -eu
ip tuntap add name ogstun mode tun
ip addr add "$1" dev ogstun
ip link set ogstun up
# The data network of the lab has a route to the UE pool. Only traffic to
# other networks needs an address translation.
iptables -t nat -A POSTROUTING -s "$2" ! -o ogstun ! -d "$3" -j MASQUERADE
exec open5gs-upfd -c /etc/lab/upf.yaml

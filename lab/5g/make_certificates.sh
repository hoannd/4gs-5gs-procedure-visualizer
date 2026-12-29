#!/bin/sh
# Make a CA and one certificate for each network function of the lab.
# Usage: make_certificates.sh <output directory>
# The keys are new for each run and are never in the repository.
set -eu
cd "$1"
new_key() { openssl ecparam -name prime256v1 -genkey -noout -out "$1.key"; }
new_key ca
openssl req -x509 -new -key ca.key -subj "/CN=PSIM lab CA" -days 30 -out ca.crt
for nf in amf ausf bsf nrf nssf pcf smf udm udr; do
  new_key "$nf"
  openssl req -new -key "$nf.key" -subj "/CN=$nf.psim.test" -out "$nf.csr"
  echo "subjectAltName=DNS:$nf.psim.test" > "$nf.ext"
  openssl x509 -req -in "$nf.csr" -CA ca.crt -CAkey ca.key -CAcreateserial \
    -days 30 -extfile "$nf.ext" -out "$nf.crt" 2> /dev/null
done
chmod a+r ./*

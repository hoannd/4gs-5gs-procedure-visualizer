#!/usr/bin/env bash
# Prepare the User-Mode Linux guest of the lab: kernel, and disk with images.
# It keeps the result in $LAB_CACHE, so the next run does only what is missing.
# LAB_BUILD_CA: CA file of a proxy that ends TLS, only for such a network.
set -euo pipefail
KERNEL_TAG=v7.3.11
KERNEL_COMMIT=5e357b17c0c27529e0b1b9f1cf9abac3050b4d6f
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cache="${LAB_CACHE:-$HOME/.cache/psim-lab}"
mkdir -p "$cache"

if [[ ! -x $cache/linux-uml ]]; then
  for tool in git make gcc flex bison bc; do
    command -v "$tool" > /dev/null || { echo "missing tool: $tool" >&2; exit 1; }
  done
  src="$(mktemp -d)"
  trap 'rm -rf "$src"' EXIT
  sh "$here/../images/fetch_source.sh" https://github.com/gregkh/linux \
    "$KERNEL_TAG" "$KERNEL_COMMIT" "$src/linux"
  cd "$src/linux"
  make ARCH=um x86_64_defconfig
  ./scripts/kconfig/merge_config.sh -m .config "$here/uml.config"
  make ARCH=um olddefconfig
  grep -qx CONFIG_IP_SCTP=y .config
  make ARCH=um -j"$(nproc)" linux
  strip -o "$cache/linux-uml.new" linux
  mv "$cache/linux-uml.new" "$cache/linux-uml"
  cd "$here"
fi

if [[ ! -f $cache/disk.img ]]; then
  images=(psim-lab/open5gs:2.8.0-psim1 psim-lab/ueransim:3.4.0-psim1
    psim-lab/srsran-4g:26.10-psim2 psim-lab/capture:0.1.0
    psim-lab/packetrusher:2.0.0-psim1 mongo:8.0.40)
  missing=()
  for image in "${images[@]:0:5}"; do
    docker image inspect "$image" > /dev/null 2>&1 \
      || missing+=("$(basename "${image%:*}")")
  done
  ((${#missing[@]} == 0)) || "$here/../images/build_images.sh" "${missing[@]}"
  docker image inspect mongo:8.0.40 > /dev/null 2>&1 || docker pull mongo:8.0.40

  args=()
  [[ -z ${HTTPS_PROXY:-} ]] || args=(--network host --build-arg "HTTPS_PROXY=$HTTPS_PROXY")
  for stage in guest disk; do
    docker build "${args[@]}" --target "$stage" \
      -t "psim-lab/uml-$stage:0.1.0" "$here"
  done

  # Load the images on the host with the Docker Engine of the guest: the same
  # work inside User-Mode Linux takes many minutes.
  volume=psim-lab-uml-docker
  docker volume rm --force "$volume" > /dev/null
  docker save "${images[@]}" | docker run --rm -i --privileged \
    -v "$volume:/var/lib/docker" psim-lab/uml-guest:0.1.0 bash -c '
      dockerd --bridge=none --iptables=false > /tmp/dockerd.log 2>&1 &
      for _ in $(seq 60); do docker info > /dev/null 2>&1 && break; sleep 1; done
      docker load || { cat /tmp/dockerd.log >&2; exit 1; }
      kill %1 && wait'
  rm -f "$cache/disk.new"
  docker run --rm -v "$cache:/out" -v "$volume:/rootfs/var/lib/docker:ro" \
    psim-lab/uml-disk:0.1.0 disk.new 12G
  docker volume rm "$volume" > /dev/null
  mv "$cache/disk.new" "$cache/disk.img"
fi
echo "ready: $cache"

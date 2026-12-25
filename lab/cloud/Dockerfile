# The User-Mode Linux guest. Stage "guest" is its root file system: Docker
# Engine and an init script. Stage "disk" writes that file system to an ext4
# image, so that the host never unpacks it.
FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09 AS guest
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends \
      docker.io docker-compose-v2 iproute2 iptables kmod procps \
 && rm -rf /var/lib/apt/lists/*
COPY init.sh /sbin/lab-init

FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09 AS disk
COPY --from=guest / /rootfs
ENTRYPOINT ["sh", "-c", "truncate -s \"$2\" \"/out/$1\" && mkfs.ext4 -q -F -d /rootfs \"/out/$1\"", "make_disk"]

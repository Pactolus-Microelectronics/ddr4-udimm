#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Run kicad-cli from the official image, with the current directory as its working directory.
#
# Why not "container:" for the whole job: the image runs as its own user, who may not write into the folder that
# actions/checkout uses. The usual way out is to run the job as root. Here only kicad-cli is in the container. It
# runs as the user who calls it, without network, without capabilities and without any other file of the machine.
set -euo pipefail

# kicad/kicad:10.0.9 on Docker Hub, a stable release (kicad.org, 2026-12-12). The digest fixes the content.
IMAGE='kicad/kicad:10.0.9@sha256:a76312572fee46b01e877c387935de542c5715d5c538ae7a6b3557663e92cc10'

exec docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
  --read-only --tmpfs /tmp:mode=1777 --env HOME=/tmp \
  --user "$(id -u):$(id -g)" --volume "$PWD:/work" --workdir /work \
  --entrypoint kicad-cli "$IMAGE" "$@"

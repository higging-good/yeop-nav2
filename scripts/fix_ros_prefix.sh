#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BOOKBOT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

mkdir -p "${BOOKBOT_ROOT}/ros_prefix/share/ament_index/resource_index/packages"
mkdir -p "${BOOKBOT_ROOT}/ros_prefix/share"

: > "${BOOKBOT_ROOT}/ros_prefix/share/ament_index/resource_index/packages/bookbot_urdf_8_10"
rm -f "${BOOKBOT_ROOT}/ros_prefix/share/bookbot_urdf_8_10"
ln -s ../../bookbot_urdf_8_10 "${BOOKBOT_ROOT}/ros_prefix/share/bookbot_urdf_8_10"

echo "Updated ros_prefix package shim:"
ls -l "${BOOKBOT_ROOT}/ros_prefix/share/bookbot_urdf_8_10"


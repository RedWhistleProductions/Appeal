#!/usr/bin/env bash
set -euo pipefail
apt-get update -qq
apt-get install --reinstall -y /packages/appeal_1.0.0.beta2_amd64.deb python3 xvfb xauth > /packages/clean-deb-install.log 2>&1
appeal --help
xvfb-run -a python3 /source/Tests/Linux_Installed_Deb_Tests.py

#!/bin/bash

set -Eeuo pipefail
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
trap "echo -e '\a'" EXIT

echoc() {
    echo "$(tput setaf $1)$2$(tput sgr0)"
}

WORKDIR="workdir"
ESTIMATES="results/estimates.json"
DURATION="$1"

mkdir -p "$(dirname "$ESTIMATES")"

pyimpl="cpython-3.13"
rm -rf ".venv" src/__pycache__

echoc 3 "# creating venv"
uv -q venv -p "$pyimpl" --managed-python .venv
uv pip install backports.zstd

echoc 3 "# python version"
.venv/bin/python -V

echoc 3 "# prepare benchmark"
time .venv/bin/python -m src estimate "$WORKDIR" "$ESTIMATES" "$DURATION"

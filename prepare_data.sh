#!/bin/bash

set -Exeuo pipefail
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
trap "echo -e '\a'" EXIT

WORKDIR="workdir"

# make sure directory does not exist already
[ ! -e "$WORKDIR" ]
mkdir -p "$WORKDIR"
cd "$WORKDIR"

# download enwik9
curl -SLo "enwik9.zip" "https://enwik9.zip"
[ "$(sha256sum -b "enwik9.zip" | awk '{print $1}')" == "99cdb5ac84392252d3f0912ccedd195bc95bd80cbef3b0cdf2eee4ad9a3b7a51" ]
unzip "enwik9.zip"
rm "enwik9.zip"

# create files
head -c 1000 "enwik9" > "enwik.1k"
head -c 1000000 "enwik9" > "enwik.1M"
head -c 1000000000 "enwik9" > "enwik.1G"
rm enwik9

# compress files
for level in "3" "10" "17"; do
    for size in "1k" "1M" "1G"; do
        zstd -T1 "-$level" "enwik.$size" -o "enwik.$size.$level.zst"
    done
done

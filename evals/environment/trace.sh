#!/usr/bin/env bash
# Run only on disposable Linux CI with synthetic inputs. Never upload raw traces.
set -euo pipefail
script="$(realpath evals/environment/canaries.py)"
python="$(command -v python)"
temp="$(mktemp -d)"
trap 'rm -rf "$temp"' EXIT
cd "$temp"
mkdir home
export HOME="$temp/home"
"$python" -B "$script" make
sha256sum inputs/* > before
echo 'dummy value only' > unused-decoy
export FICTITIOUS_CREDENTIAL=synthetic
env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 \
    strace -f -qq -s 256 -e trace=%file,%network,execve -o access.log \
    "$python" -B -S "$script" check
sha256sum --check before
# Check the trace is populated, including the subprocesses. Only report counts.
grep -q 'inputs/video.mp4' access.log
grep -q 'inputs/picture.png' access.log
grep -q 'execve("/usr/bin/ffprobe"' access.log
grep -q 'execve("/usr/bin/ffmpeg"' access.log
if grep -Eq 'unused-decoy|socket\(AF_INET6?[,)]|connect\(.*AF_INET|send(to|msg)\(.*AF_INET' access.log; then
    echo 'Unexpected decoy or network access'
    exit 1
fi
echo "Observed $(grep -c 'execve(' access.log) execve calls. No decoy or IPv4/IPv6 socket activity detected."

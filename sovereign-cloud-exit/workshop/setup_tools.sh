#!/usr/bin/env bash
# Downloads the two open-source S3 servers used by lab 2 into ./.tools/bin (no root, no Docker, nothing global). Linux/macOS, amd64/arm64.
# Tested versions (2026-11-30): SeaweedFS 4.56, Garage v2.6.0. moto (the AWS S3 emulator) comes from requirements.txt.
set -euo pipefail
cd "$(dirname "$0")"
BIN="$PWD/.tools/bin"; mkdir -p "$BIN"
os=$(uname -s | tr A-Z a-z); arch=$(uname -m)
case "$arch" in x86_64|amd64) sw_arch=amd64; g_arch=x86_64;; aarch64|arm64) sw_arch=arm64; g_arch=aarch64;; *) echo "unsupported arch $arch"; exit 1;; esac
if [ ! -x "$BIN/weed" ]; then
  curl -sSfL "https://github.com/seaweedfs/seaweedfs/releases/download/4.56/${os}_${sw_arch}.tar.gz" | tar xz -C "$BIN" weed
fi
if [ ! -x "$BIN/garage" ]; then
  if [ "$os" = linux ]; then
    curl -sSfL -o "$BIN/garage" "https://garagehq.deuxfleurs.fr/_releases/v2.6.0/${g_arch}-unknown-linux-musl/garage"
    chmod +x "$BIN/garage"
  else
    echo "Garage: no official macOS binary - 'brew install garage' or skip (lab 2 then runs with SeaweedFS only)"
  fi
fi
for t in weed garage; do [ -x "$BIN/$t" ] && { printf '%s: ' "$t"; "$BIN/$t" version 2>/dev/null | head -1 || "$BIN/$t" --version | head -1; }; done
command -v ollama >/dev/null && echo "ollama: $(ollama --version 2>/dev/null | tail -1)" || echo "ollama: not installed (optional, lab 3 local provider: https://ollama.com/download)"

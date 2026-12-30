#!/bin/sh
# Download the pinned release into the checkout. No system or shell changes.
set -eu
cd "$(dirname "$0")/.."
version=0.0.28
case "$(uname -sm)" in
    "Darwin arm64")
        host=macos-arm64
        digest=67037f4b13d6e8eacfd9f320dac2a02f9f6fe393263bed06d02ba281db2d9ee1 ;;
    "Linux x86_64")
        host=linux-x86_64
        digest=6722f48ec0407017595c0539682077132385607710f1657e3766884a6483365b ;;
    "Linux aarch64")
        host=linux-arm64
        digest=657610f36a2c0b04148a651f2f1308f58ef304e11f2991a4b7e0ad2207db1bce ;;
    *)
        echo "No pinned compiler archive for $(uname -sm)." >&2
        exit 1 ;;
esac
mkdir -p .local
if [ -e .local/toolchain ]; then
    if [ -x .local/toolchain/blood ] && .local/toolchain/blood --version | grep -F "blood $version "; then
        exit 0
    fi
    echo "An existing .local/toolchain directory does not contain Blood $version." >&2
    exit 1
fi
tmp=$(mktemp -d .local/install.XXXXXX)
trap 'rm -rf "$tmp"' EXIT
archive="blood-$version-$host.tar.gz"
curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 \
    "https://github.com/anomalyco/blood/releases/download/v$version/$archive" -o "$tmp/$archive"
if command -v sha256sum >/dev/null 2>&1; then
    echo "$digest  $tmp/$archive" | sha256sum -c -
else
    echo "$digest  $tmp/$archive" | shasum -a 256 -c -
fi
mkdir "$tmp/release"
tar -xzf "$tmp/$archive" -C "$tmp/release"
"$tmp/release/blood" --version
mv "$tmp/release" .local/toolchain

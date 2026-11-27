#!/bin/sh
set -eu
cd "$(dirname "$0")/custom_components/orange_refurbished_monitor/brand"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
curl -fL --max-time 30 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c8/Orange_logo.svg/500px-Orange_logo.svg.png' -o "$tmp"
# Ensure PNG signature before replacing local icons.
[ "$(od -An -tx1 -N8 "$tmp" | tr -d ' \n')" = '89504e470d0a1a0a' ]
cp "$tmp" icon.png
cp "$tmp" logo.png
printf '%s\n' 'Orange-logo geïnstalleerd.'

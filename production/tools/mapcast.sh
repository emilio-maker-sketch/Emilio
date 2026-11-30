#!/usr/bin/env bash
# Run the mapcast skill's renderer in this cloud container.
# - clones mapcast once into ~/.cache/mapcast-src (npm registry + GitHub are reachable),
# - points it at the preinstalled Chromium (its own Chromium download host is blocked here),
# - routes Node's fetch through the session proxy so satellite tiles (NASA GIBS, EOX) load.
# Usage: production/tools/mapcast.sh render scene.json -o out.mp4   (any mapcast CLI arguments)
set -e
SRC="$HOME/.cache/mapcast-src"
if [ ! -f "$SRC/bin/mapcast.js" ]; then
  git clone --depth 1 -q https://github.com/21prnv/mapcast.git "$SRC"
  (cd "$SRC" && npm ci --silent --ignore-scripts)
  sed -i "s|  const opts = { args: \['--disable-web-security'\] };|  const opts = { args: ['--disable-web-security'], ...(process.env.MAPCAST_CHROMIUM ? { executablePath: process.env.MAPCAST_CHROMIUM } : {}) };|" "$SRC/src/render.js"
fi
CHROME=$(ls -d /opt/pw-browsers/chromium-*/chrome-linux64/chrome 2>/dev/null | head -1)
export MAPCAST_CHROMIUM="${MAPCAST_CHROMIUM:-$CHROME}"
export NODE_USE_ENV_PROXY=1 NODE_NO_WARNINGS=1
[ -f /root/.ccr/ca-bundle.crt ] && export NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt
exec node "$SRC/bin/mapcast.js" "$@"

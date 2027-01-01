#!/bin/sh
# Opens the story full screen in your browser. Needs uv. Run:  sh present.sh
set -e
cd "$(dirname "$0")"
PORT="${PORT:-8765}"
WORK="$(mktemp -d)"
mkdir "$WORK/content"
cp -R data images geography-of-absence.jGIS "$WORK/content/"
echo "Building the full-screen version (about a minute the first time)..."
(cd "$WORK" && uvx --python 3.13 --from jupyterlite-core --with jupytergis-lite --with specta --with jupyter-server \
  jupyter-lite build --contents content --output-dir site > build.log 2>&1) || { tail -20 "$WORK/build.log"; exit 1; }
URL="http://localhost:$PORT/specta/index.html?path=geography-of-absence.jGIS"
echo "Open $URL"
echo "Press Control-C here to stop."
(sleep 1; command -v open > /dev/null && open "$URL") &
exec uv run --no-project --python 3.13 python -m http.server "$PORT" --bind 127.0.0.1 -d "$WORK/site" > /dev/null 2>&1

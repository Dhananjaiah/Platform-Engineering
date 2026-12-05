#!/usr/bin/env bash
# ./build.sh <version> [broken]   build and push one version of eta-api; record its digest in ../digests.txt
set -euo pipefail
ver="$1"; mode="${2:-ok}"
mkdir -p site
cat > site/index.html <<HTML
<!doctype html>
<h1>eta-api</h1>
<p>Version $ver. Owned by team checkout.</p>
HTML
if [ "$mode" = broken ]; then answer='return 503 "ETA service unavailable\n"'; else answer='return 200 "ETA 25 minutes\n"'; fi
cat > default.conf <<CONF
server {
  listen 8080;
  location / { root /usr/share/nginx/html; }
  location = /eta { default_type text/plain; $answer; }
}
CONF
cat > Dockerfile <<'DOCKER'
FROM quay.io/nginx/nginx-unprivileged:1.31.10-alpine
COPY site/ /usr/share/nginx/html/
COPY default.conf /etc/nginx/conf.d/default.conf
DOCKER
docker build -q -t localhost:5001/eta-api:$ver . > /dev/null
docker push -q localhost:5001/eta-api:$ver > /dev/null
digest=$(docker inspect --format '{{index .RepoDigests 0}}' localhost:5001/eta-api:$ver)
echo "$ver $digest" >> ../digests.txt
echo "$ver $digest"

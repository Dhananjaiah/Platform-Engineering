#!/usr/bin/env bash
# ./register.sh <repo-folder> <file>   e.g.  ./register.sh order-status-api catalog-info.yaml
./api.sh catalog/locations -X POST \
  -d "{\"type\":\"url\",\"target\":\"http://localhost:8099/$1/$2\"}" | python3 -c "
import json,sys; print('registered', json.load(sys.stdin)['location']['target'])"

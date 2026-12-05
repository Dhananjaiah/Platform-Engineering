# commit <message>   -> makes a real commit, prints its short sha
commit()      { ( cd menu-api-src && echo "$1" >> changes.txt && git add -A && git commit -qm "$1" && git rev-parse --short HEAD ); }
# commit_time <sha>  -> the commit's real timestamp (epoch seconds)
commit_time() { git -C menu-api-src show -s --format=%ct "$1"; }
# ship <sha>         -> deploy that commit, wait for the rollout, append a ledger row
ship() {
  local sha=$1 ok=0
  kubectl -n catalog set env deploy/menu-api APP_COMMIT="$sha" >/dev/null
  kubectl -n catalog rollout status deploy/menu-api --timeout=60s >/dev/null 2>&1 && ok=1
  echo "$(date +%s),$(commit_time "$sha"),$sha,1,$ok" >> deploys.csv
}

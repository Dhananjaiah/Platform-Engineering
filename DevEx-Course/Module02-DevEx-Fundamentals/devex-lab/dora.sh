#!/usr/bin/env bash
# Reads deploys.csv and recoveries.csv. Output: the five DORA software delivery metrics.
awk -F, 'NR>1 {
  n++; if ($1<first||first==0) first=$1; if ($1>last) last=$1
  if ($5==0) failed++
  if ($4==0) unplanned++
  if ($4==1 && $5==1) lt[++k]=$1-$2          # lead time: planned, successful deploys only
}
END {
  # median of lead times
  for (i=1;i<=k;i++) for (j=i+1;j<=k;j++) if (lt[j]<lt[i]) {t=lt[i];lt[i]=lt[j];lt[j]=t}
  med = (k%2) ? lt[(k+1)/2] : (lt[k/2]+lt[k/2+1])/2
  span = last-first; if (span<1) span=1
  printf "THROUGHPUT\n"
  printf "  Change lead time (median)        : %d s   (%d planned, successful deploys)\n", med, k
  printf "  Deployment frequency             : %d deploys in %d s  (%.1f per minute)\n", n, span, n/(span/60)
  printf "INSTABILITY\n"
  printf "  Change fail rate                 : %d of %d = %.1f%%\n", failed, n, failed/n*100
  printf "  Deployment rework rate           : %d of %d = %.1f%%\n", unplanned, n, unplanned/n*100
}' deploys.csv
awk -F, 'NR>1 {d=$2-$1; s+=d; c++} END {if (c) printf "  Failed deployment recovery time  : %.0f s   (%d incident)\n", s/c, c; else print "  Failed deployment recovery time  : n/a (no incidents)"}' recoveries.csv

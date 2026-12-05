#!/usr/bin/env bash
# Highest-pain friction areas, the capability that addresses each, and whether it is built.
awk -F, 'FILENAME=="friction_to_capability.csv" && FNR>1 { cap[$1]=$2; next }
         FILENAME=="capabilities.csv"            && FNR>1 { st[$1]=$5; next }
         FILENAME=="../devex-lab/survey.csv" && FNR==1 { for(i=2;i<=NF;i++) n[i]=$i; next }
         FILENAME=="../devex-lab/survey.csv" { for(i=2;i<=NF;i++) s[i]+=$i; c++ }
         END { for(i=2;i<=NF;i++) { a=n[i]; k=cap[a]; status=(k ~ /^\(/) ? "n/a" : st[k]
                printf "%.2f %-18s %-18s %s\n", s[i]/c, a, k, status } }' \
  friction_to_capability.csv capabilities.csv ../devex-lab/survey.csv | sort -nr

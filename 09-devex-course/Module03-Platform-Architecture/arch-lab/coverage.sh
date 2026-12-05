#!/usr/bin/env bash
# Coverage per plane: how many of its capabilities are built.
awk -F, 'NR>1 { t[$3]++; if ($5=="built") b[$3]++ }
  END { for (p in t) { bar=""; for (i=0;i<t[p];i++) bar = bar (i<b[p] ? "#" : ".")
        printf "%-22s %d/%d built  [%s]\n", p, b[p]+0, t[p], bar } }' capabilities.csv | sort

# Pinned versions (checked 2026-12-04)

Every lab installs exactly these. The build aborts if the tools on the machine differ (`build/versions.json`).

| Tool | Version | How it was verified | Course note |
|---|---|---|---|
| Kubernetes | 1.37 (node `v1.37.0`) | kind v0.33.0 default node image; `dl.k8s.io/release/stable.txt` = v1.37.3 | 1.37 patch support ends 2027-10-28 (endoflife.date) |
| kubectl | v1.37.3 | `dl.k8s.io/release/stable.txt` | |
| kind | v0.33.0 | Go module proxy `sigs.k8s.io/kind@latest` (a 0.34 *alpha* exists; not used) | |
| Helm | **v4.3.2** | `get.helm.sh/helm-latest-version`; helm.sh docs | Helm 3 reached end of feature releases Sept 2026. Renamed flags: `--atomic`→`--rollback-on-failure`, `--force`→`--force-replace`. Server-side apply is the default. |
| Argo CD | v3.6.4 | Go module proxy | planned (Module 8) |
| Argo Rollouts | v1.10.2 | Go module proxy | planned (Module 8) |
| Crossplane | v2.5.0 | Go module proxy | planned (Module 4) |
| Kyverno | v1.20.0 | Go module proxy | planned (Module 12) |
| Terraform / OpenTofu | v1.17.3 / v1.13.11 | Go module proxy | planned (Module 4) |
| Gateway API | v1.7.0 | Go module proxy; kubernetes.io blog (v1.6 post) | **Ingress NGINX was retired March 2026** (kubernetes.io blog), so the course teaches Gateway API |
| Envoy Gateway / NGINX Gateway Fabric | v1.10.0 / v2.9.1 | Go module proxy | planned (Module 7/9), one will be chosen |
| cert-manager | v1.21.3 | Go module proxy | |
| Backstage | `@backstage/cli` 0.36.8 | npm registry | planned (Module 5); `create-app` version to be re-checked then |
| App image | nginx-unprivileged 1.31.10-alpine | quay.io tag list | runs as non-root, port 8080 |

## Docs read for Module 1 and what they changed
- **Pod Security Standards** (kubernetes.io): our manifest already satisfies the `restricted` profile (non-root, `allowPrivilegeEscalation: false`, `seccompProfile`, `capabilities.drop: [ALL]`), so the lab enforces `restricted`, not `baseline`, and proves it with a rejected root pod.
- **Helm 4** (helm.sh overview/blog): course teaches Helm 4 only; renamed flags above.
- **Ingress NGINX retirement + Gateway API v1.6** (kubernetes.io blog): HTTP routing modules use Gateway API.
- Release-note pages for 1.36/1.37 could only be read partially; items taken from them are limited to those the sources state directly.

## Sources read for Module 2 (checked 2026-12-05)
- **DORA metrics** — dora.dev/guides/dora-metrics (updated Jan 2026) and dora.dev/insights/dora-metrics-history: five metrics (change lead time, deployment frequency, failed deployment recovery time, change fail rate, deployment rework rate); MTTR renamed/narrowed in 2023, rework rate added in 2024. **The guide publishes no performance-tier thresholds**, so the course quotes none; it teaches comparing a service with its own history and warns against metrics as targets (Goodhart's law), as the page does.
- **DevEx framework** — Noda, Storey, Forsgren, Greiler, ACM Queue: three dimensions (feedback loops, cognitive load, flow state). Confirmed from secondary summaries and the ACM Queue listing; the full paper text was not read, so no publication year is stated on the slides.
- **SPACE** — Forsgren, Storey et al., "The SPACE of Developer Productivity", ACM Queue / CACM 2021: Satisfaction & well-being, Performance, Activity, Communication & collaboration, Efficiency & flow. Confirmed from search results to the ACM pages; full text not read.
- **Sample data:** the Module 2 developer survey (30 fictional developers) is generated with a fixed seed and is labelled as sample data on the page and slides. All deployment, rollout and DORA numbers are measured on the lab cluster.

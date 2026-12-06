# Roll back a bad release
Run kubectl rollout undo on the deployment to return to the previous version. For progressive releases, abort the rollout in Argo Rollouts.
Check the error rate in Prometheus afterwards: the alert should resolve within a minute or two.
Also known as: undo, revert, go back, broken deploy, failing release, previous version

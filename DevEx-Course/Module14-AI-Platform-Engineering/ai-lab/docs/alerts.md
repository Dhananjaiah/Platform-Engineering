# Understanding an alert
ErrorBudgetFastBurn means the service is failing requests faster than its objective allows. Open the failure ratio in Prometheus, find the path that fails, then read the logs.
Every log line has a request id. Search for one failing id to see everything that request did.
Also known as: page, paged, error budget, burn rate, pager, meaning

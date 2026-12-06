# Create a new service
Start from the golden path template in the portal. It creates the repository, the pipeline and the Kubernetes manifests.
The pipeline lints, tests, builds and scans the image, then Argo CD deploys it to staging.
You do not write a Dockerfile or deployment YAML by hand.
Also known as: new project, microservice, scaffold, bootstrap, start

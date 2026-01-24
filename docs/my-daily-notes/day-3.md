# Day 2

### Goal
ArgoCD Depolyment and Exposed

### What I did
1. configure local kubectl to be able to manage the cluster without ssh connections
2. continue learn about argo
3. installed argocd cli tool (stable version)
4. deployed argocd
5. learn about ingress & ingress controllers (selected because port-forward is tied to the terminal locally which is good only for development, the load balancer needs to be created multiple time; one for each service)
6. exposing argocd-server (api server) via ingress (the manifest is in https://github.com/AhmedYaseenDev/orange-interview-gitops/tree/main/argocd)
7. logged in using the host mentioned in the ingress resource (argocd login argocd.37.27.14.170.nip.io --insecure)
8. password changed


### Challenges

##### exposing the argocd
I wasn't be able to expose the argocd-server because:
- I used the option 1 (with ssl-passthrough annotation) from the official argocd website
- it was needs more complex configuration i.e. enable ssl-passthrough in the daemonset argocd-server
- So that, I choosed the ssl-termination (option 2) because it is more simple


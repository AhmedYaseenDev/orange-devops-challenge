## This file contains scripts which contains the commands used in this task

### RKE2 installation (1VM for the master and the worker)

1. run all commands in the script `rke2-k8s-cluster-install.sh` and make sure that the service running as shown in pic.2
2. add the path `/var/lib/rancher/rke2/bin/` to `PATH` to be able to run kubectl and access all rke2 binaries
3. copy this kubeconfig file (store in: `/etc/rancher/rke2/rke2.yaml`) to the path `~/.kube/config`
4. reboot the machine
5. test using this command `kubectl get pods`

ref: 
- https://docs.rke2.io/install/quickstart#server-node-installation
- https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/

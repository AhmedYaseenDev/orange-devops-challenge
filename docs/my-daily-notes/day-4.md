## Day 4

### Goal for today
deploy and expose the boutique app
(This required me to redo the previous work again.)

### What I did
- tried multiple solutions (see challenges below)
- redo all previous steps again because of the machine arch was arm not intel
- app deployed and exposed


### Challenges / Blockers
- application degraded (see docs/screenshots/7-argo-application-degraded.png)
= I tried multiple solutions and only one worked
1. I tried to fork the repo and change the image with the correct one
2. while searching on the correct image, I found that all is correct in the file release/kubernetes-manifiests.yaml
3. after applying the correct file, I found that the machine is arm arch however the docker images works on intel arch.

### Resources I used
- Documentation links
- Videos watched
- Articles read
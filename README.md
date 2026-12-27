# Ansible Collection - pokerops.rke2

[![Build Status](https://github.com/pokerops/ansible-collection-rke2/actions/workflows/molecule.yml/badge.svg)](https://github.com/pokerops/ansible-collection-rke2/actions/wofklows/molecule.yml)
[![Ansible Galaxy](http://img.shields.io/badge/ansible--galaxy-pokerops.rke2-blue.svg)](https://galaxy.ansible.com/ui/repo/published/pokerops/rke2/)

An opinionated [ansible collection](https://galaxy.ansible.com/ui/repo/published/pokerops/rke2/) to install and manage rke2 clusters matching standard components:

- [MetalLB](https://metallb.universe.tf/)
- [Longhorn](https://longhorn.io/)
- [CertManager](https://cert-manager.io/docs/)
- [Ingress Nginx](https://kubernetes.github.io/ingress-nginx/)
- [Traefik Ingress](https://doc.traefik.io/traefik/reference/install-configuration/providers/kubernetes/kubernetes-ingress/)
- [ArgoCD](https://argo-cd.readthedocs.io/en/stable/)
- [KSM](https://github.com/kubernetes/kube-state-metrics)
- [Vector](https://vector.dev/)
- [VictoriaLogs](https://github.com/VictoriaMetrics/VictoriaLogs)
- [VictoriaMetrics](https://github.com/VictoriaMetrics/VictoriaMetrics)

Default installation uses [ArgoCD Applications](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) to deploy and manage the following components:

- [Keel](https://keel.sh/)
- [Kubernetes Reflector](https://github.com/emberstack/kubernetes-reflector)
- [SeaweedFS Operator](https://github.com/seaweedfs/seaweedfs-operator)
- [Sealed Secrets](https://github.com/bitnami-labs/sealed-secrets)
- [Strimzi Operator](https://strimzi.io/)
- [Trivy Operator](https://github.com/aquasecurity/trivy-operator)
- [Velero](https://velero.io/)
- [Zalando Postgres Operator](https://github.com/zalando/postgres-operator)
- [Kube State Metrics](https://github.com/kubernetes/kube-state-metrics)
- [Grafana Alloy Operator](https://github.com/grafana/alloy-operator)
- [SeaweedFS Operator](https://github.com/seaweedfs/seaweedfs-operator)

## Collection Variables

The following is the list of parameters intended for end-user manipulation:

Cluster wide parameters

| Parameter                                 |                              Default | Type   | Description                                                                                                      | Required |
| :---------------------------------------- | -----------------------------------: | :----- | :--------------------------------------------------------------------------------------------------------------- | :------- |
| rke2_cluster_name                         |                                  n/a | string | Cluster name, immutable after creation                                                                           | yes      |
| rke2_version                              |                       v1.33.9+rke2r1 | string | RKE2 version to deploy                                                                                           | no       |
| rke2_nolog                                |                                 true | bool   | Toggle flag for logging sensitive statements                                                                     | no       |
| rke2_config_hostnames                     |                                 true | bool   | Toggle flag for cluster hostfile entry configuration                                                             | no       |
| rke2_retry_num                            |                                   10 | bool   | Max number of task retries                                                                                       | no       |
| rke2_retry_delay                          |                                   30 | bool   | Task delay on retries                                                                                            | no       |
| rke2_min_vcpus                            |                                    4 | int    | Minimum vcpus per node, checked before install                                                                   | no       |
| rke2_min_memory_gb                        |                                    8 | int    | Minimum memory (GB) per node, 90% of it must be available                                                        | no       |
| rke2_logging_format                       |                                 json | string | Log format of the Kubernetes components and metrics-server; "" for their default                                 | no       |
| rke2_logging_endpoint                     |                                      | string | Optional remote log destination (host:port); logs always go to the local store too                               | no       |
| rke2_logging_tls_enabled                  |                                false | bool   | Use mTLS from the log agent to the remote log ingestor                                                           | no       |
| rke2_logging_memory                       |                                512Mi | string | Memory limit for the cluster-local VictoriaLogs store                                                            | no       |
| rke2_logging_buffer_size                  |                           1073741824 | int    | Per-node disk buffer (bytes) for unsent remote logs; survives agent restarts                                     | no       |
| rke2_logging_buffer_when_full             |                          drop_newest | string | When the remote log buffer is full: drop_newest drops remote events; block also stalls the local store           | no       |
| rke2_logging_ignore_older_secs            | rke2_logging_retention_days \* 86400 | int    | Pod log files untouched this long are skipped, older lines dropped; 0 keeps them                                 | no       |
| rke2_logging_read_from                    |                            beginning | string | Where the log agent starts a pod log file it has no checkpoint for (beginning, end)                              | no       |
| rke2_logging_throttle_threshold           |                                    0 | int    | Max events per window per container log file, the rest dropped; 0 disables                                       | no       |
| rke2_logging_throttle_window_secs         |                                    1 | int    | Window for rke2_logging_throttle_threshold, in seconds                                                           | no       |
| rke2_logging_retention_days               |                                    3 | int    | Days the local log store (VictoriaLogs) keeps logs; the oldest go first past 85% disk use                        | no       |
| rke2_logging_volume_size                  |                                  5Gi | string | Local log store volume size                                                                                      | no       |
| rke2_logging_storage_class                |                                      | string | Local log store storage class; empty uses the cluster default                                                    | no       |
| rke2_logging_velero_exclude               |                                 true | bool   | Keep the local log store volume out of Velero backups, see [Store volumes](#store-volumes)                       | no       |
| rke2_kubevip_address                      |                                   "" | string | Control plane floating IP held by kube-vip (L2/ARP); "" disables kube-vip                                        | no       |
| rke2_registration_address                 |                                   "" | string | Load balancer agents register through, see [Supervisor addresses](#supervisor-addresses); servers never use it   | no       |
| rke2_registration_port                    |                                 9345 | int    | Supervisor port on rke2_registration_address                                                                     | no       |
| rke2_evict_timeout                        |                                  300 | bool   | Node drain eviction timeout in seconds                                                                           | no       |
| rke2_image_prune_enabled                  |                                 true | bool   | Daily 03:00 cron that removes unused container images on every node; false removes the cron                      | no       |
| rke2_registry_enable                      |                                 true | bool   | Embedded registry mirror (Spegel) sharing images between nodes; false pulls each image per node                  | no       |
| rke2_sysctl_apparmor_restrict_unconfined  |                                    0 | int    | AppArmor unconfined-restriction sysctl on nodes; 0 avoids stacked container labels on Ubuntu 26.04               | no       |
| rke2_ippool_private                       |                                  n/a | string | Private IP pool CIDR                                                                                             | yes      |
| rke2_ippool_public                        |                                  n/a | string | Public IP pool CIDR                                                                                              | no       |
| rke2_certmanager_issuer_name              |                       cluster-issuer | string | Name of the cert-manager cluster issuer                                                                          | no       |
| rke2_certmanager_acme_secret [1]          |                                  n/a | string | Secret name for ACME challenge                                                                                   | no       |
| rke2_certmanager_acme_email [1]           |                                  n/a | string | Email for ACME challenge                                                                                         | no [1]   |
| rke2_argocd_hostname                      |     "argocd.{{ rke2_cluster_name }}" | string | ArgoCD hostname                                                                                                  | no       |
| rke2_argocd_values                        |                           object [2] | dict   | Helm chart values for ArgoCD chart                                                                               | no       |
| rke2_argocd_apps_deploy                   |                                 true | dict   | Toggle flag for ArgoCD Applications chart deployment                                                             | no       |
| rke2_argocd_apps_values                   |                                  n/a | dict   | Helm chart values for ArgoCD Applications chart                                                                  | no       |
| rke2_argocd_values_configs                |                                   {} | dict   | ArgoCD configs, override for default ArgoCD chart values                                                         | no       |
| rke2_argocd_values_notifications          |                                   {} | dict   | ArgoCD notifications, override for default ArgoCD chart values                                                   | no       |
| rke2_argocd_exec_timeout                  |                                   3m | string | ArgoCD exec timeout (Go duration), also sets the controller's repo server timeout; see [3]                       | no       |
| rke2_argocd_redis_ha_enabled              |                                 true | bool   | ArgoCD Redis HA toggle, override for default ArgoCD chart values                                                 | no       |
| rke2_argocd_controller_replicas           |                                    2 | int    | ArgoCD controller replicas, override for default ArgoCD chart values                                             | no       |
| rke2_argocd_server_replicas               |                                    2 | int    | ArgoCD server replicas, override for default ArgoCD chart values                                                 | no       |
| rke2_argocd_reposerver_replicas           |                                    2 | int    | ArgoCD repo server replicas, override for default ArgoCD chart values                                            | no       |
| rke2_argocd_applicationset_replicas       |                                    2 | int    | ArgoCD applicationset replicas, override for default ArgoCD chart values                                         | no       |
| rke2_argocd_apps_pokerops_revision        |                                 HEAD | string | PokerOps ArgoCD revision, used to deploy base cluster assets                                                     | no       |
| rke2_argocd_apps_directory_include        |                     "{_.yml,_.yaml}" | string | Glob of the `argocd/applications` and `argocd/monitoring` files deployed                                         | no       |
| rke2_argocd_apps_directory_exclude        |                                   "" | string | Glob of the files skipped from those directories, see [Argo CD app removal](#argo-cd-app-removal)                | no       |
| rke2_longhorn_hostname                    |   "longhorn.{{ rke2_cluster_name }}" | string | Longhorn UI hostname                                                                                             | no       |
| rke2_longhorn_replica_count               |                                    3 | int    | Default Longhorn volume replica count; needs at least this many hosts with scheduling allowed                    | no       |
| rke2_longhorn_allow_scheduling            |                                 true | bool   | Per-host: false keeps Longhorn replicas off this host; checked against rke2_longhorn_replica_count               | no       |
| rke2_metrics_endpoint                     |                                      | string | Optional remote metrics destination (remote_write URL); metrics always go to the local store too                 | no       |
| rke2_metrics_store_retention_days         |                                    3 | int    | Days the local metrics store (VictoriaMetrics) keeps metrics; by age only, a full volume turns it read-only      | no       |
| rke2_metrics_store_volume_size            |                                  5Gi | string | Local metrics store volume size                                                                                  | no       |
| rke2_metrics_store_storage_class          |                                      | string | Local metrics store storage class; empty uses the cluster default                                                | no       |
| rke2_metrics_store_memory                 |                                512Mi | string | Memory limit for the cluster-local VictoriaMetrics store                                                         | no       |
| rke2_metrics_store_velero_exclude         |                                 true | bool   | Keep the local metrics store volume out of Velero backups, see [Store volumes](#store-volumes)                   | no       |
| rke2_metrics_cluster_id                   |              {{ rke2_cluster_name }} | string | Cluster label stamped on every metric                                                                            | no       |
| rke2_metrics_tls_enabled                  |                                false | bool   | Use mTLS from Alloy to the remote metrics ingestor                                                               | no       |
| rke2_metrics_scraper_memory               |                                  1Gi | string | Memory limit for the Alloy metrics collector                                                                     | no       |
| rke2_vector_memory                        |                                  1Gi | string | Memory limit for Vector.dev                                                                                      | no       |
| rke2_vector_image                         |        timberio/vector:0.62.0-debian | string | Vector agent image; the debian variant carries journalctl for node journal logs. Pinned, bumped by Renovate | no       |
| rke2_coredns_cpu_limit                    |                                 500m | string | CoreDNS per-pod CPU limit, override for default rke2-coredns chart values                                        | no       |
| rke2_coredns_memory_limit                 |                                512Mi | string | CoreDNS per-pod memory limit, override for default rke2-coredns chart values                                     | no       |
| rke2_coredns_autoscaler_cores_per_replica |                                  128 | int    | Cluster cores per CoreDNS replica, override for default rke2-coredns autoscaler                                  | no       |
| rke2_coredns_autoscaler_nodes_per_replica |                                    8 | int    | Cluster nodes per CoreDNS replica, override for default rke2-coredns autoscaler                                  | no       |
| rke2_coredns_autoscaler_min_replicas      |                                    2 | int    | Minimum CoreDNS replicas, override for default rke2-coredns autoscaler                                           | no       |
| rke2_nginx_http2_enabled                  |                                 true | bool   | ingress nginx http2 enable                                                                                       | no       |

[1] rke2_certmanager_acme_email is required whenever rke2_certmanager_acme_secret is set
[2] rke2_argocd_values default is as follows:

```yaml
redis-ha:
  enabled: true
controller:
  replicas: 2
server:
  replicas: 2
  ingress:
    enabled: true
    https: true
    ingressClassName: traefik-private
    hostname: "argocd.{{ rke2_cluster_name }}"
    annotations:
      nginx.ingress.kubernetes.io/backend-protocol: "HTTPS"
repoServer:
  replicas: 2
applicationSet:
  replicas: 2
configs:
  params:
    application.namespaces: "*"
    applicationsetcontroller.namespaces: "*"
    controller.repo.server.timeout.seconds: 360
global:
  env:
    - name: ARGOCD_EXEC_TIMEOUT
      value: 3m
```

`configs` is `rke2_argocd_values_configs` merged over the
`controller.repo.server.timeout.seconds` param, so setting other configs
there keeps the timeout.

[3] `rke2_argocd_exec_timeout` sets `ARGOCD_EXEC_TIMEOUT`, the limit on each
command the repo server runs (`git fetch`, `helm template`, ...). The
application controller has its own limit on a whole manifest request,
`controller.repo.server.timeout.seconds` (Argo CD's default 60s), which the
collection sets to twice the exec timeout (360s for `3m`): room for a
full-length fetch and a render. Were it lower, it would cut fetches off
whatever the exec timeout, and an interrupted fetch writes no refs, so the
next one starts over; on a slow path to a large repository that leaves
Applications `Unknown` with `DeadlineExceeded` for good. To allow slower
fetches, raise `rke2_argocd_exec_timeout` past the time a full fetch takes.

## Collection roles

- pokerops.rke2.components
- [pokerops.rke2.rke2](https://github.com/lablabs/ansible-role-rke2)

## Collection playbooks

- pokerops.rke2.install: Install and (re)configure cluster
- pokerops.rke2.deploy: Deploy individual cluster components
- pokerops.rke2.secrets: Deploy cluster secrets
- pokerops.rke2.init: Deploy base cluster components
- pokerops.rke2.update: Update OS for rke2 cluster members
- pokerops.rke2.frr: Run an FRR BGP router for MetalLB peers on a test host (see below)

## Supervisor addresses

Every node's `server:` (the rke2 supervisor on port 9345 it registers
through) is set by `pokerops.rke2.cluster`:

- **Servers** use the server before them in the sorted list of
  `rke2_server` hosts, the first wrapping to the last. A server never points
  at itself, at the kube-vip VIP or at a load balancer, since any of those
  can lead back to itself: it then dials its own supervisor, which can leak
  connections on 9345 or keep it from restarting. A cluster with one server
  keeps rke2's default.
- **Agents** use `rke2_registration_address` when set, else the kube-vip VIP,
  else the first server. Once joined, an agent learns every server and only
  falls back to this address when it can reach none of them.

On a new cluster the first server bootstraps on its own and the rest join
through their peer, so servers join one after another. On an existing
cluster, the rke2 role restarts each node whose `server:` changed one at a
time, waiting for every node to be ready before the next. That happens on the
first run after upgrading to 0.12.0 (servers move to their peer) and for agents
when `rke2_registration_address` is set or changed; pods keep running.

A load balancer in `rke2_registration_address` must:

- forward TCP 9345 to every server as plain L4 passthrough: rke2 pins the
  server CA and uses client certificates there, so TLS termination or
  HTTP/websocket profiles break it
- keep idle connections longer than 60s, the tunnel's keepalive timeout
  (it pings every 5s)
- be reached by a name or address in the servers' `tls-san`, such as the
  `rke2_api_url` host, which the collection already adds

## Local logs

Every node's pod and node logs (kubelet, containerd, rke2) also go to a
cluster-local VictoriaLogs store in the `monitoring` namespace, kept for
`rke2_logging_retention_days`, for troubleshooting when the remote endpoint is
unreachable or not set. It has no Ingress, and its NetworkPolicy admits only the
log agents and Alloy; reach it through a port-forward:

```sh
kubectl -n monitoring port-forward svc/victoria-logs 9428:9428
```

Then open <http://localhost:9428/select/vmui/> for the web UI (from this
repository, `just logs` does both: it forwards and opens the browser), or query
[LogsQL](https://docs.victoriametrics.com/victorialogs/logsql/) directly:

```sh
# Errors from every pod in the last hour, by namespace
curl -s localhost:9428/select/logsql/query \
  --data-urlencode 'query=_time:1h level:error | stats by (kubernetes.pod_namespace) count()'
# One node's kubelet log, newest last
curl -s localhost:9428/select/logsql/query \
  --data-urlencode 'query=_time:30m node:="my-node" unit:="kubelet" | sort by (_time)'
# Follow a namespace live
curl -sN localhost:9428/select/logsql/tail \
  --data-urlencode 'query=kubernetes.pod_namespace:="argocd"'
```

Fields are the pipeline's normalized ones (`node`, `unit`, `level`, `msg`,
`log.*`, `kubernetes.*`). Anyone with cluster-admin can alter this store; it is
for speed, not a record of evidence.

## Local metrics

Alloy also writes every metric it collects, after its cardinality drops, to a
cluster-local VictoriaMetrics store in the `monitoring` namespace, kept for
`rke2_metrics_store_retention_days`. It runs on every cluster that deploys
the argocd apps (`rke2_argocd_apps_deploy`, which bring the Alloy operator and
the Prometheus CRDs), with or without `rke2_metrics_endpoint`. Like the log
store it has no Ingress, and its NetworkPolicy admits only Alloy; reach it
through a port-forward:

```sh
kubectl -n monitoring port-forward svc/victoria-metrics 8428:8428
```

Then open <http://localhost:8428/vmui/> for the web UI (`just metrics` does
both), or query it with PromQL/MetricsQL:

```sh
# Pods restarting in the last hour
curl -s localhost:8428/api/v1/query \
  --data-urlencode 'query=increase(kube_pod_container_status_restarts_total[1h]) > 0'
# Every scrape target and whether it is up
curl -s localhost:8428/api/v1/query --data-urlencode 'query=up'
```

Retention is by age only: unlike VictoriaLogs, the store doesn't drop old data
when its volume fills, it stops accepting writes, so size
`rke2_metrics_store_volume_size` for the retention period. Anyone with
cluster-admin can alter this store; it is for speed, not a record of evidence.

The monitoring apps (`argocd/monitoring/`: the Prometheus CRDs, the Alloy
operator and kube-state-metrics) are their own app-of-apps, filtered by the
same `rke2_argocd_apps_directory_include` and `_exclude` globs as the rest.
To leave metrics out while keeping the argocd apps, keep
`prometheus-crds.yml` out of the globs, with either:

```yaml
rke2_argocd_apps_directory_exclude: "prometheus-crds.yml"
rke2_argocd_apps_directory_include: "{reflector.yml,sealedsecrets.yml,velero.yml}"
```

Without the CRDs the other two monitoring apps aren't deployed either, the
components this collection deploys come up with their ServiceMonitors off,
and the VictoriaMetrics store and Alloy collector are not deployed. A glob
the collection can't read the way Argo CD does (an unterminated `{`, `[` or
escape, or an empty alternative) fails the play rather than guessing.

The optional operators get the same treatment: a cluster that leaves
`strimzi.yml` or `trivy-operator.yml` out of the globs skips their
monitoring resources too, e.g. to deploy everything but Strimzi:

```yaml
rke2_argocd_apps_directory_exclude: "strimzi.yml"
```

Excluding an app on a cluster that already runs it removes it, see
[Argo CD app removal](#argo-cd-app-removal).

## Ingress controller removal

Each ingress controller is its own Argo CD application, named after its
class: `nginx-private`, `nginx-public`, `traefik-private` and
`traefik-public`. Setting `rke2_nginx_controller_deploy` or
`rke2_traefik_controller_deploy` to false removes that controller's
classes, and leaving `rke2_ippool_public` undefined or empty removes both
public ones, then the `metallb-public` address pool, once no Service has
an address from it or asks for it. A removed controller's application is
deleted with everything it deployed, and so is its namespace (`nginx` once
both nginx classes are gone). The ingress class admission policies then
allow only the classes still deployed, and are removed with the last one.

A class is only removed when nothing uses it. Ingresses naming it, and
Traefik resources labelled `traefik.io/class` with it, stop the run before
anything is deleted, so move them first (`rke2_argocd_ingress_class` and
`rke2_longhorn_ingress_class` among them). Traefik's CRDs stay, as with
`helm uninstall`: both Traefik controllers use them, and deleting a CRD
deletes every resource of its kind.

## Argo CD app removal

Excluding an app from the globs on a cluster that runs it deletes its Argo
CD application. What goes with it depends on the app:

| App                                                                         | Deleted                                         | Left in place                                                      |
| --------------------------------------------------------------------------- | ----------------------------------------------- | ------------------------------------------------------------------ |
| keel, reflector, kube-state-metrics                                         | everything the app deployed                     | what it created itself, such as the copies reflector made          |
| alloy-operator, prometheus-crds, trivy-operator, velero, seaweedfs-operator | everything the app deployed, its CRDs included  | nothing of its kinds: deleting a CRD deletes every resource of it  |
| sealed-secrets                                                              | the controller                                  | its CRD, every SealedSecret and the Secrets unsealed from them     |
| postgres-operator, strimzi                                                  | only the application                            | the operator and everything else, no longer managed by Argo CD     |

- Namespaces Argo CD created for an app stay.
- Deleting the Prometheus CRDs deletes every ServiceMonitor, PodMonitor and
  PrometheusRule, other apps' included; the collection turns its monitors
  off on the same run (see [Local metrics](#local-metrics)).
- Velero's Backup objects go, the backups in object storage don't:
  reinstalled against the same bucket, Velero finds them again.
- SeaweedFS clusters go with their CRDs; their volume claims stay.
- PostgreSQL and Kafka clusters need their operator's cluster roles (and
  PostgreSQL pods its priority class), so those operators keep running.
  Uninstall one by deleting its resources by hand. The collection's Kafka
  metrics ConfigMap and PodMonitors stay too.
- Including an app again takes over whatever it left behind.

Applications get this behaviour from the collection version that adds it,
when Argo CD syncs them while they're still included. Upgrade first and
exclude apps in a later run: an app excluded in the upgrade run itself is
left running, unmanaged.

## Store volumes

The local VictoriaLogs and VictoriaMetrics stores each keep their data on one
volume claim, `server-volume-victoria-logs-0` and
`server-volume-victoria-metrics-0` in the `monitoring` namespace.

**Size.** Raising `rke2_logging_volume_size` or
`rke2_metrics_store_volume_size` grows the claim in place; its StorageClass
must set `allowVolumeExpansion`. A claim can't shrink, so a smaller size keeps
the claim's.

**Backups.** By default Velero leaves both volumes out
(`rke2_logging_velero_exclude`, `rke2_metrics_store_velero_exclude`). Their
data only lives a few days and the remote endpoints hold the record, and the
stores merge and delete their part files constantly, which fails file-system
backups that list a directory and then open its files; a failed volume can
hold up Velero's whole backup queue for the backup's `itemOperationTimeout`.
Excluded, the store pod carries
`backup.velero.io/backup-volumes-excludes: server-volume` (file-system backups
in opt-out mode) and the claim `velero.io/exclude-from-backup: "true"` (every
backup, snapshots included). A restore then leaves the store to start empty on
a new claim. Before this default, these volumes were backed up wherever Velero
backed up every volume; set the variables to `false` to keep doing so.

The StatefulSet's volume template can't change in place, so a new size or
exclusion setting on a running store deletes the StatefulSet, leaving its pod
serving, and Argo CD recreates it from the new values; the store restarts
once.

## FRR test router

`pokerops.rke2.frr` runs [FRR](https://frrouting.org/) in a Docker container on the host
running your test environment (`localhost` unless `rke2_frr_host` is set). It accepts BGP
sessions from every address on the test network, so MetalLB speakers on the cluster members
peer with it and LoadBalancer addresses become routes on that host. It is the router this
collection's own `converged` and `full` scenarios test against. It does nothing unless
`rke2_metallb_mode` is `bgp`.

Import it before `pokerops.rke2.install`, and again with `rke2_frr_state: absent` on teardown:

```yaml
- name: Configure FRR router
  import_playbook: pokerops.rke2.frr
```

```yaml
- name: Destroy FRR router
  import_playbook: pokerops.rke2.frr
  vars:
    rke2_frr_state: absent
```

| Parameter               |                      Default | Type   | Description                                                    | Required |
| :---------------------- | ---------------------------: | :----- | :------------------------------------------------------------- | :------- |
| rke2_frr_address        |              libvirt_address | string | Host address CIDR on the network cluster members peer over     | yes [3]  |
| rke2_frr_asn            |         rke2_metallb_bgp_asn | int    | ASN shared with MetalLB peers (iBGP)                           | yes [3]  |
| rke2_frr_state          |                      present | string | `present` to deploy, `absent` to remove container and config   | no       |
| rke2_frr_host           |                    localhost | string | Inventory host that runs the router                            | no       |
| rke2_frr_group          | rke2_agent, else rke2_server | string | Group whose hosts the router balances routes over (ECMP paths) | no       |
| rke2_frr_version        |                       10.5.3 | string | FRR image tag                                                  | no       |
| rke2_frr_image          |        quay.io/frrouting/frr | string | FRR image repository                                           | no       |
| rke2_frr_container      |                          frr | string | Container name                                                 | no       |
| rke2_frr_config_dir     |            /var/lib/rke2-frr | string | Host directory mounted as the container's `/etc/frr`           | no       |
| rke2_frr_install_docker |                         true | bool   | Install and start `docker.io` first (apt based hosts)          | no       |

[3] Not required when the default is defined

Cluster members must be able to reach `rke2_frr_address`, and the collection
`community.docker` must be installed on the controller.

## Testing

You can test the collection directly from sources using command `just test`

Role releases are ci/cd tested against the following distributions:

- Ubuntu Noble
- Ubuntu Jammy

## License

This project is licensed under the terms of the [MIT License](https://opensource.org/license/mit)

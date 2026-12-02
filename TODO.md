# Roadmap

## Monitoring

These have no ServiceMonitor/PodMonitor and no chart metrics flag enabled:

- keel
- reflector

## Deprecations

- Drop longhorn deprecated endpoints transform from `playbooks/templates/vector/pipeline.j2.yml`
  once Longhorn v1.14.0 lands in the repository and the deprecation fixes have been verified
  to ship in that release

## Security

- Implement a registration mechanism for clusters configured by the collection
- Implement a secure access mechanisms for clusters

## Testing

- Add molecule scenario for Sealed Secrets backup and restore

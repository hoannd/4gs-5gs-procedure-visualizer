// The addresses of the pages of Studio. IDs have characters such as `@`.

export function buildTraceLink(traceId: string): string {
  return `/studio/traces/${encodeURIComponent(traceId)}`;
}

export function buildManifestLink(manifestId: string): string {
  return `/studio/manifests/${encodeURIComponent(manifestId)}`;
}

export function buildUELink(manifestId: string, ueId: string): string {
  return `${buildManifestLink(manifestId)}/ues/${encodeURIComponent(ueId)}`;
}

export function buildInstanceLink(
  manifestId: string,
  instanceId: string,
): string {
  return `${buildManifestLink(manifestId)}/instances/${encodeURIComponent(instanceId)}`;
}

export function buildBindingSetLink(bindingSetId: string): string {
  return `/studio/bindingsets/${encodeURIComponent(bindingSetId)}`;
}

export function buildPackLink(packId: string): string {
  return `/studio/packs/${encodeURIComponent(packId)}`;
}

/** Return the last part of an ID such as `ue-09371fd3b553-1`. */
export function getNumber(id: string): string {
  return id.slice(id.lastIndexOf("-") + 1);
}

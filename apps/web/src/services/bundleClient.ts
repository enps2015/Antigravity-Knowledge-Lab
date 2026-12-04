import type {
  ClimateData,
  EvidenceData,
  HealthData,
  LaboratoryData,
  LatestReleasePointer,
  OverviewData,
  QualityData,
  ReleaseEnvelope,
  SanitationData,
  TerritorialData,
} from "../types/contracts";

const resourceCache = new Map<string, Promise<unknown>>();

async function fetchJson<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error(`Falha ao carregar recurso publico (${res.status}): ${url}`);
  }
  return (await res.json()) as T;
}

export function clearBundleCache(): void {
  resourceCache.clear();
}

export async function getLatestRelease(): Promise<LatestReleasePointer> {
  const key = "/data/latest-release.json";
  if (!resourceCache.has(key)) {
    resourceCache.set(key, fetchJson<LatestReleasePointer>(key));
  }
  return resourceCache.get(key) as Promise<LatestReleasePointer>;
}

async function fetchReleaseResource<T>(fileName: string): Promise<T> {
  const ptr = await getLatestRelease();
  if (ptr.sdc_gate_status !== "APPROVED") {
    throw new Error("Release bloqueado pelo Portao SDC.");
  }
  const url = `${ptr.base_path}/${fileName}`;
  if (!resourceCache.has(url)) {
    resourceCache.set(url, fetchJson<T>(url));
  }
  return resourceCache.get(url) as Promise<T>;
}

export function fetchOverview(): Promise<ReleaseEnvelope<OverviewData>> {
  return fetchReleaseResource<ReleaseEnvelope<OverviewData>>("overview.json");
}

export function fetchTerritorial(): Promise<ReleaseEnvelope<TerritorialData>> {
  return fetchReleaseResource<ReleaseEnvelope<TerritorialData>>("territorial.json");
}

export function fetchHealth(): Promise<ReleaseEnvelope<HealthData>> {
  return fetchReleaseResource<ReleaseEnvelope<HealthData>>("health.json");
}

export function fetchSanitation(): Promise<ReleaseEnvelope<SanitationData>> {
  return fetchReleaseResource<ReleaseEnvelope<SanitationData>>("sanitation.json");
}

export function fetchClimate(): Promise<ReleaseEnvelope<ClimateData>> {
  return fetchReleaseResource<ReleaseEnvelope<ClimateData>>("climate.json");
}

export function fetchLaboratory(): Promise<ReleaseEnvelope<LaboratoryData>> {
  return fetchReleaseResource<ReleaseEnvelope<LaboratoryData>>("laboratory.json");
}

export function fetchQuality(): Promise<ReleaseEnvelope<QualityData>> {
  return fetchReleaseResource<ReleaseEnvelope<QualityData>>("quality.json");
}

export function fetchEvidence(): Promise<ReleaseEnvelope<EvidenceData>> {
  return fetchReleaseResource<ReleaseEnvelope<EvidenceData>>("evidence.json");
}

export function fetchTopoJson(): Promise<Record<string, unknown>> {
  return fetchReleaseResource<Record<string, unknown>>("rmb-8mun.topojson");
}

export function fetchSdcGateReport(): Promise<Record<string, unknown>> {
  return fetchReleaseResource<Record<string, unknown>>("sdc-gate-report.json");
}

export function fetchPublicManifest(): Promise<Record<string, unknown>> {
  return fetchReleaseResource<Record<string, unknown>>("public-manifest.json");
}

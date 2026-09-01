import type { RecordsResponse, TrackingRecord } from "./types";

export type RecordsFilter = {
  createdFrom?: string;
  createdTo?: string;
  result?: "ok" | "error";
};

export async function fetchRecords(
  page = 1,
  limit = 10,
  filters: RecordsFilter = {}
): Promise<RecordsResponse> {
  const params = new URLSearchParams({
    page: String(page),
    limit: String(limit)
  });

  if (filters.createdFrom) params.set("created_from", filters.createdFrom);
  if (filters.createdTo) params.set("created_to", filters.createdTo);
  if (filters.result) params.set("result", filters.result);

  const response = await fetch(`/api/records?${params.toString()}`);
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Could not load tracking history.");
  }

  return {
    records: data.records ?? [],
    pagination: data.pagination ?? {
      page,
      limit,
      total: data.records?.length ?? 0,
      totalPages: 1,
      hasPrevious: false,
      hasNext: false
    }
  };
}

export async function predictImage(file: File): Promise<TrackingRecord> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch("/api/predict", {
    method: "POST",
    body: formData
  });
  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "PPE screening failed");
  }

  return data as TrackingRecord;
}

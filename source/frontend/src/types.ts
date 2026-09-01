export type Detection = {
  label: string;
  normalizedLabel: string;
  confidence: number;
  box: {
    x1: number;
    y1: number;
    x2: number;
    y2: number;
  };
};

export type TrackingRecord = {
  id: string;
  personId: string;
  filename: string;
  contentType?: string;
  createdAt: string;
  imageUrl?: string;
  cloudinaryPublicId?: string;
  prediction: string;
  score: number;
  minConfidence?: number;
  pass: boolean;
  missing: string[];
  detectedItems?: string[];
  requiredItems?: string[];
  detections: Detection[];
};

export type RecordsPagination = {
  page: number;
  limit: number;
  total: number;
  totalPages: number;
  hasPrevious: boolean;
  hasNext: boolean;
};

export type RecordsResponse = {
  records: TrackingRecord[];
  pagination: RecordsPagination;
};

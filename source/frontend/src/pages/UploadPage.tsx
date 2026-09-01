import React from "react";
import { Activity, RefreshCcw, UploadCloud } from "lucide-react";
import { predictImage } from "../api";
import { AnnotatedPreview } from "../components/AnnotatedPreview";
import { ResultSummary } from "../components/ResultSummary";
import type { TrackingRecord } from "../types";

type UploadPageProps = {
  onOpenTracking: () => void;
};

export function UploadPage({ onOpenTracking }: UploadPageProps) {
  const [previewUrl, setPreviewUrl] = React.useState("");
  const [viewMode, setViewMode] = React.useState<"raw" | "detected">("raw");
  const [current, setCurrent] = React.useState<TrackingRecord | null>(null);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState("");

  async function uploadImage(file: File) {
    setError("");
    setLoading(true);
    setViewMode("raw");
    setCurrent(null);
    setPreviewUrl(URL.createObjectURL(file));

    try {
      const data = await predictImage(file);
      setCurrent(data);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Could not complete the PPE screening.",
      );
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    setCurrent(null);
    setPreviewUrl("");
    setViewMode("raw");
    setError("");
  }

  return (
    <section className="grid">
      <div className="inspectPanel">
        <div className="panelHead">
          <div>
            {/* <p className="eyebrow">PPE screening</p> */}
            <h1>Check protective equipment before entry</h1>
          </div>
          <div className="actions">
            <button
              className="iconButton"
              type="button"
              onClick={reset}
              title="Reset"
            >
              <RefreshCcw size={18} />
            </button>
            <button
              className="textButton"
              type="button"
              onClick={onOpenTracking}
            >
              <Activity size={17} />
              <span>Screening Log</span>
            </button>
          </div>
        </div>

        {previewUrl && (
          <div className="previewToolbar">
            <div className="viewModeTabs" aria-label="Image view mode">
              <button
                className={`viewModeButton ${viewMode === "raw" ? "active" : ""}`}
                type="button"
                onClick={() => setViewMode("raw")}
              >
                Raw
              </button>
              <button
                className={`viewModeButton ${viewMode === "detected" ? "active" : ""}`}
                type="button"
                onClick={() => setViewMode("detected")}
              >
                Detect
              </button>
            </div>
          </div>
        )}

        <label className="dropzone">
          <input
            type="file"
            accept="image/*"
            disabled={loading}
            onChange={(event) => {
              const file = event.target.files?.[0];
              if (file) void uploadImage(file);
            }}
          />
          {previewUrl ? (
            <AnnotatedPreview
              src={previewUrl}
              detections={current?.detections ?? []}
              showDetections={viewMode === "detected"}
            />
          ) : (
            <div className="emptyUpload">
              <UploadCloud size={42} />
              <strong>Select an image to inspect</strong>
              <span>
                Use a clear photo of the staff member before entering the care
                area.
              </span>
            </div>
          )}
          {loading && (
            <div className="loadingOverlay" role="status" aria-live="polite">
              <span className="spinner large" />
              <strong>Reviewing PPE...</strong>
              <span>Checking required protective equipment in the image.</span>
            </div>
          )}
        </label>

        {error && <p className="error">{error}</p>}
      </div>

      <ResultSummary record={current} loading={loading} />
    </section>
  );
}

import { CheckCircle2, ExternalLink, ShieldAlert, ShieldCheck, XCircle } from "lucide-react";
import type { Detection, TrackingRecord } from "../types";

type ResultSummaryProps = {
  record: TrackingRecord | null;
  loading: boolean;
};

const DEFAULT_REQUIRED_ITEMS = ["Coverall", "Face_Shield", "Gloves", "Goggles", "Mask"];
const DEFAULT_MIN_CONFIDENCE = 0.6;

function getBestConfidence(detections: Detection[], label: string) {
  const matchingDetections = detections.filter(
    (item) => item.normalizedLabel === label,
  );

  if (!matchingDetections.length) return null;
  return Math.max(...matchingDetections.map((item) => item.confidence));
}

export function ResultSummary({ record, loading }: ResultSummaryProps) {
  const requiredItems = record?.requiredItems?.length
    ? record.requiredItems
    : DEFAULT_REQUIRED_ITEMS;
  const minConfidence = record?.minConfidence ?? DEFAULT_MIN_CONFIDENCE;
  const minConfidencePercent = Math.round(minConfidence * 100);
  const checklist = requiredItems.map((item) => {
    const confidence = record ? getBestConfidence(record.detections, item) : null;
    const confidencePercent = confidence === null ? null : Math.round(confidence * 100);
    const meetsThreshold = confidencePercent !== null && confidencePercent >= minConfidencePercent;

    return {
      item,
      confidence,
      confidencePercent,
      meetsThreshold
    };
  });

  return (
    <aside className="resultPanel">
      <div className="panelHead compactHead">
        <div>
          <p className="eyebrow">Assessment</p>
          <h2>PPE Readiness</h2>
        </div>
        {record && (
          <span className={record.pass ? "status ok" : "status danger"}>
            {record.pass ? "Pass" : "Missing"}
          </span>
        )}
      </div>

      {loading && (
        <div className="loadingCard" role="status" aria-live="polite">
          <span className="spinner" />
          <strong>Checking protective equipment</strong>
          <span>Reviewing the image for the required PPE items.</span>
        </div>
      )}

      <div className="scoreBox">
        {record?.pass ? <CheckCircle2 size={28} /> : <ShieldCheck size={28} />}
        <div>
          <span>Safety score</span>
          <strong>{record ? `${record.score}%` : "0%"}</strong>
        </div>
      </div>

      {record ? (
        <div className="recordMeta">
          <div>
            <span>Clearance</span>
            <strong>{record.prediction}</strong>
          </div>
          <div>
            <span>Time</span>
            <strong>{new Date(record.createdAt).toLocaleString("en-US")}</strong>
          </div>
        </div>
      ) : (
        <p className="muted resultHint">The PPE assessment will appear here after screening finishes.</p>
      )}

      <section>
        <div className="sectionTitleRow">
          <h2>Required PPE Checklist</h2>
          <span>{`>= ${minConfidencePercent}%`}</span>
        </div>
        <div className="safetyChecklist">
          {checklist.map((item) => (
            <div
              className={item.meetsThreshold ? "checkItem pass" : "checkItem fail"}
              key={item.item}
            >
              {item.meetsThreshold ? (
                <CheckCircle2 size={18} />
              ) : (
                <XCircle size={18} />
              )}
              <span>
                <strong>{item.item}</strong>
                <small>
                  {item.confidence === null
                    ? "Not detected"
                    : `${item.confidencePercent}% confidence`}
                </small>
              </span>
              <b>{item.meetsThreshold ? "Meets" : "Below"}</b>
            </div>
          ))}
        </div>
      </section>

      <section>
        <h2>Missing PPE</h2>
        <div className="chips">
          {record?.missing.length ? (
            record.missing.map((item) => (
              <span className="chip danger" key={item}>
                {item}
              </span>
            ))
          ) : (
            <span className="chip ok">{record ? "Full PPE" : "No data yet"}</span>
          )}
        </div>
      </section>

      {record?.detectedItems?.length ? (
        <section>
          <h2>Items Found</h2>
          <div className="chips">
            {record.detectedItems.map((item) => (
              <span className="chip" key={item}>
                {item}
              </span>
            ))}
          </div>
        </section>
      ) : null}

      <section>
        <h2>Confidence Details</h2>
        <div className="detections">
          {record?.detections.length ? (
            record.detections.map((item, index) => (
              <div className="detectRow" key={`${item.label}-${index}`}>
                <span>
                  {item.label}
                  <small>{item.normalizedLabel}</small>
                </span>
                <strong>{Math.round(item.confidence * 100)}%</strong>
              </div>
            ))
          ) : (
            <p className="muted">No objects detected yet.</p>
          )}
        </div>
      </section>

      {record && !record.pass && (
        <div className="warningBox">
          <ShieldAlert size={18} />
          <span>Remind the person to add missing PPE before allowing entry.</span>
        </div>
      )}

      {record?.imageUrl && (
        <a className="linkButton" href={record.imageUrl} target="_blank" rel="noreferrer">
          <ExternalLink size={17} />
          <span>View captured image</span>
        </a>
      )}
    </aside>
  );
}

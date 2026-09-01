import React from "react";
import {
  CalendarDays,
  Image,
  RefreshCcw,
  UploadCloud,
  X
} from "lucide-react";
import { fetchRecords } from "../api";
import type { RecordsPagination, TrackingRecord } from "../types";

type TrackingPageProps = {
  onOpenUpload: () => void;
};

type DateFilters = {
  startDate: string;
  endDate: string;
};

type ResultFilter = "all" | "ok" | "error";

type LogFilters = DateFilters & {
  result: ResultFilter;
};

function getLocalDayStart(dateValue: string) {
  const [year, month, day] = dateValue.split("-").map(Number);
  return new Date(year, month - 1, day);
}

function buildRecordFilters({ startDate, endDate, result }: LogFilters) {
  const filters: {
    createdFrom?: string;
    createdTo?: string;
    result?: "ok" | "error";
  } = {};

  if (startDate) {
    filters.createdFrom = getLocalDayStart(startDate).toISOString();
  }

  if (endDate) {
    const end = getLocalDayStart(endDate);
    end.setDate(end.getDate() + 1);
    filters.createdTo = end.toISOString();
  }

  if (result !== "all") {
    filters.result = result;
  }

  return filters;
}

export function TrackingPage({ onOpenUpload }: TrackingPageProps) {
  const [records, setRecords] = React.useState<TrackingRecord[]>([]);
  const [page, setPage] = React.useState(1);
  const [filters, setFilters] = React.useState<LogFilters>({
    startDate: "",
    endDate: "",
    result: "all"
  });
  const [pagination, setPagination] = React.useState<RecordsPagination | null>(
    null,
  );
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState("");

  async function loadRecords(nextPage = page, nextFilters = filters) {
    setError("");
    setLoading(true);

    try {
      const recordFilters = buildRecordFilters(nextFilters);
      const data = await fetchRecords(nextPage, 10, recordFilters);
      setRecords(data.records);
      setPagination(data.pagination);
      setPage(data.pagination.page);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "The screening log is unavailable.",
      );
    } finally {
      setLoading(false);
    }
  }

  React.useEffect(() => {
    void loadRecords(1);
  }, []);

  const hasActiveFilter = Boolean(
    filters.startDate || filters.endDate || filters.result !== "all",
  );

  function applyFilter<Key extends keyof LogFilters>(
    field: Key,
    value: LogFilters[Key],
  ) {
    const nextFilters = { ...filters, [field]: value };
    setFilters(nextFilters);
    void loadRecords(1, nextFilters);
  }

  function clearFilters() {
    const nextFilters: LogFilters = {
      startDate: "",
      endDate: "",
      result: "all"
    };
    setFilters(nextFilters);
    void loadRecords(1, nextFilters);
  }

  return (
    <section className="history pagePanel">
      <div className="panelHead">
        <div>
          <p className="eyebrow">Screening log</p>
          <h1>PPE Screening History</h1>
        </div>
        <div className="actions">
          <button
            className="iconButton"
            type="button"
            onClick={() => void loadRecords(page)}
            title="Refresh"
          >
            <RefreshCcw size={18} />
          </button>
          <button className="textButton" type="button" onClick={onOpenUpload}>
            <UploadCloud size={17} />
            <span>New Screening</span>
          </button>
        </div>
      </div>

      <div className="filterBar">
        <label className="dateFilter">
          <CalendarDays size={17} />
          <span>Start Date</span>
          <input
            type="date"
            value={filters.startDate}
            onChange={(event) => applyFilter("startDate", event.target.value)}
            disabled={loading}
          />
        </label>
        <label className="dateFilter">
          <CalendarDays size={17} />
          <span>End Date</span>
          <input
            type="date"
            value={filters.endDate}
            onChange={(event) => applyFilter("endDate", event.target.value)}
            disabled={loading}
          />
        </label>
        <div className="viewModeTabs" aria-label="Result filter">
          <button
            className={`viewModeButton ${filters.result === "all" ? "active" : ""}`}
            type="button"
            onClick={() => applyFilter("result", "all")}
            disabled={loading}
          >
            All
          </button>
          <button
            className={`viewModeButton ${filters.result === "error" ? "active" : ""}`}
            type="button"
            onClick={() => applyFilter("result", "error")}
            disabled={loading}
          >
            Error
          </button>
          <button
            className={`viewModeButton ${filters.result === "ok" ? "active" : ""}`}
            type="button"
            onClick={() => applyFilter("result", "ok")}
            disabled={loading}
          >
            No Error
          </button>
        </div>
        {hasActiveFilter && (
          <button
            className="iconButton"
            type="button"
            onClick={clearFilters}
            title="Clear filters"
            disabled={loading}
          >
            <X size={18} />
          </button>
        )}
      </div>

      <div className="trackingMeta">
        <span className="status">
          {loading
            ? "Loading"
            : pagination
              ? `${pagination.total} records`
              : `${records.length} records`}
        </span>
        {pagination && (
          <span className="muted pageStatus">
            Page {pagination.page} of {pagination.totalPages}
          </span>
        )}
        {error && <p className="error compact">{error}</p>}
      </div>

      <div className="tableWrap">
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Result</th>
              <th>Score</th>
              <th>Missing</th>
              <th>Image</th>
            </tr>
          </thead>
          <tbody>
            {records.map((record) => (
              <tr key={record.id}>
                <td>{new Date(record.createdAt).toLocaleString("en-US")}</td>
                <td>{record.pass ? "Pass" : "Missing"}</td>
                <td>{record.score}%</td>
                <td>
                  {record.missing.length ? record.missing.join(", ") : "None"}
                </td>
                <td>
                  {record.imageUrl ? (
                    <a
                      className="imageLink"
                      href={record.imageUrl}
                      target="_blank"
                      rel="noreferrer"
                      title="View captured image"
                    >
                      <Image size={16} />
                      <span className="srOnly">View captured image</span>
                    </a>
                  ) : (
                    "None"
                  )}
                </td>
              </tr>
            ))}
            {!records.length && (
              <tr>
                <td colSpan={5}>
                  {hasActiveFilter
                    ? "No screenings match these filters."
                    : "No screenings have been recorded yet."}
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div className="paginationBar">
        <button
          className="textButton secondary"
          type="button"
          disabled={loading || !pagination?.hasPrevious}
          onClick={() => void loadRecords(page - 1)}
        >
          Previous
        </button>
        <span className="pageStatus">
          {pagination ? `${records.length} shown / 10 per page` : "10 per page"}
        </span>
        <button
          className="textButton secondary"
          type="button"
          disabled={loading || !pagination?.hasNext}
          onClick={() => void loadRecords(page + 1)}
        >
          Next
        </button>
      </div>

    </section>
  );
}

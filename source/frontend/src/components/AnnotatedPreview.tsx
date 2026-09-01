import React from "react";
import type { Detection } from "../types";

type RenderedImage = {
  width: number;
  height: number;
  offsetX: number;
  offsetY: number;
};

type AnnotatedPreviewProps = {
  src: string;
  detections: Detection[];
  showDetections?: boolean;
};

// Detection colors: edit this section to change class colors.
const DETECTION_COLORS: Record<string, { stroke: string; fill: string; labelBg: string }> = {
  Coverall: {
    stroke: "#ef4444",
    fill: "rgba(239, 68, 68, 0.16)",
    labelBg: "#b91c1c"
  },
  Face_Shield: {
    stroke: "#0ea5e9",
    fill: "rgba(14, 165, 233, 0.16)",
    labelBg: "#0369a1"
  },
  Gloves: {
    stroke: "#f59e0b",
    fill: "rgba(245, 158, 11, 0.18)",
    labelBg: "#b45309"
  },
  Goggles: {
    stroke: "#8b5cf6",
    fill: "rgba(139, 92, 246, 0.16)",
    labelBg: "#6d28d9"
  },
  Mask: {
    stroke: "#22c55e",
    fill: "rgba(34, 197, 94, 0.16)",
    labelBg: "#15803d"
  },
  default: {
    stroke: "#f97316",
    fill: "rgba(249, 115, 22, 0.16)",
    labelBg: "#c2410c"
  }
};

function getDetectionColor(label: string) {
  return DETECTION_COLORS[label] ?? DETECTION_COLORS.default;
}

function getRenderedImage(img: HTMLImageElement): RenderedImage {
  const container = img.parentElement?.getBoundingClientRect();
  const naturalRatio = img.naturalWidth / img.naturalHeight;
  const boxRatio = img.clientWidth / img.clientHeight;

  if (!container) {
    return { width: img.clientWidth, height: img.clientHeight, offsetX: 0, offsetY: 0 };
  }

  if (boxRatio > naturalRatio) {
    const height = img.clientHeight;
    const width = height * naturalRatio;
    return { width, height, offsetX: (container.width - width) / 2, offsetY: 0 };
  }

  const width = img.clientWidth;
  const height = width / naturalRatio;
  return { width, height, offsetX: 0, offsetY: (container.height - height) / 2 };
}

export function AnnotatedPreview({
  src,
  detections,
  showDetections = true
}: AnnotatedPreviewProps) {
  const imageRef = React.useRef<HTMLImageElement | null>(null);
  const [rendered, setRendered] = React.useState<RenderedImage | null>(null);

  React.useEffect(() => {
    function updateRenderedImage() {
      if (imageRef.current?.complete) {
        setRendered(getRenderedImage(imageRef.current));
      }
    }

    updateRenderedImage();
    window.addEventListener("resize", updateRenderedImage);
    return () => window.removeEventListener("resize", updateRenderedImage);
  }, [src]);

  return (
    <div className="annotatedPreview">
      <img
        ref={imageRef}
        src={src}
        alt="Uploaded preview"
        onLoad={() => {
          if (imageRef.current) setRendered(getRenderedImage(imageRef.current));
        }}
      />
      {rendered && showDetections && detections.length > 0 && (
        <svg
          className="boxLayer"
          viewBox={`0 0 ${imageRef.current?.naturalWidth ?? 0} ${imageRef.current?.naturalHeight ?? 0}`}
          preserveAspectRatio="none"
          style={{
            width: rendered.width,
            height: rendered.height,
            left: rendered.offsetX,
            top: rendered.offsetY
          }}
        >
          {detections.map((detection, index) => {
            const image = imageRef.current;
            if (!image?.naturalWidth || !image.naturalHeight) return null;

            const x = detection.box.x1;
            const y = detection.box.y1;
            const width = detection.box.x2 - detection.box.x1;
            const height = detection.box.y2 - detection.box.y1;
            const label = `${detection.label} ${Math.round(detection.confidence * 100)}%`;
            const labelWidth = Math.min(Math.max(label.length * 8 + 14, 80), 220);
            const labelY = y > 30 ? y - 28 : y + 6;
            const color = getDetectionColor(detection.label);

            return (
              <g className="detectGroup" key={`${detection.label}-${index}`}>
                <rect
                  className="detectRect"
                  x={x}
                  y={y}
                  width={width}
                  height={height}
                  rx={6}
                  style={{ fill: color.fill, stroke: color.stroke }}
                />
                <rect
                  className="detectLabelBg"
                  x={x}
                  y={labelY}
                  width={labelWidth}
                  height={22}
                  rx={5}
                  style={{ fill: color.labelBg }}
                />
                <text className="detectLabelText" x={x + 7} y={labelY + 15}>
                  {label}
                </text>
              </g>
            );
          })}
        </svg>
      )}
    </div>
  );
}

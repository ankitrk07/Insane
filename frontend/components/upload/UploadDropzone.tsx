"use client";

import { useRef, useState } from "react";

export function UploadDropzone({
  file,
  onFileSelected,
  uploading,
  progress,
  error,
}: {
  file: File | null;
  onFileSelected: (file: File) => void;
  uploading: boolean;
  progress: number;
  error: string | null;
}) {
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        const dropped = e.dataTransfer.files?.[0];
        if (dropped) onFileSelected(dropped);
      }}
      onClick={() => inputRef.current?.click()}
      className={`flex min-h-[220px] cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-10 text-center transition-colors ${
        dragging ? "border-accent-to bg-surface-raised" : "border-border bg-surface"
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept="video/mp4,video/quicktime,video/x-matroska,video/webm"
        className="hidden"
        onChange={(e) => {
          const selected = e.target.files?.[0];
          if (selected) onFileSelected(selected);
        }}
      />

      {!file && (
        <>
          <p className="text-lg font-medium">Drop your video here, or click to browse</p>
          <p className="mt-2 text-sm text-muted">MP4, MOV, MKV, or WebM — up to 500MB on the free trial</p>
        </>
      )}

      {file && (
        <div className="w-full max-w-sm" onClick={(e) => e.stopPropagation()}>
          <p className="truncate font-medium">{file.name}</p>
          <p className="mt-1 text-sm text-muted">{(file.size / (1024 * 1024)).toFixed(1)} MB</p>

          {uploading && (
            <div className="mt-4">
              <div className="h-2 w-full overflow-hidden rounded-full bg-surface-raised">
                <div
                  className="h-full rounded-full bg-accent-gradient transition-all"
                  style={{ width: `${progress}%` }}
                />
              </div>
              <p className="mt-2 text-sm text-muted">Uploading… {progress}%</p>
            </div>
          )}

          {!uploading && progress === 100 && <p className="mt-3 text-sm text-emerald-400">Upload complete</p>}
        </div>
      )}

      {error && <p className="mt-3 text-sm text-red-400">{error}</p>}
    </div>
  );
}

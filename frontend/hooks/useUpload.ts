"use client";

import { useState } from "react";
import { api } from "@/lib/api";

type PresignResponse = {
  upload_url: string;
  storage_key: string;
  expires_in_seconds: number;
};

export type UploadState = {
  progress: number;
  uploading: boolean;
  error: string | null;
  storageKey: string | null;
};

/** Implements the direct-to-R2 upload flow end to end: presign -> browser PUT
 * straight to R2 with progress events -> return the storage_key for POST
 * /api/jobs. The file's bytes never pass through our backend. */
export function useUpload() {
  const [state, setState] = useState<UploadState>({
    progress: 0,
    uploading: false,
    error: null,
    storageKey: null,
  });

  async function upload(file: File): Promise<string> {
    setState({ progress: 0, uploading: true, error: null, storageKey: null });

    try {
      const presign = await api.post<PresignResponse>("/api/uploads/presign", {
        filename: file.name,
        content_type: file.type || "video/mp4",
        file_size: file.size,
      });

      await new Promise<void>((resolve, reject) => {
        const xhr = new XMLHttpRequest();
        xhr.open("PUT", presign.upload_url);
        xhr.setRequestHeader("Content-Type", file.type || "video/mp4");
        xhr.upload.onprogress = (event) => {
          if (event.lengthComputable) {
            setState((s) => ({ ...s, progress: Math.round((event.loaded / event.total) * 100) }));
          }
        };
        xhr.onload = () => {
          if (xhr.status >= 200 && xhr.status < 300) resolve();
          else reject(new Error(`Upload failed with status ${xhr.status}`));
        };
        xhr.onerror = () => reject(new Error("Upload failed — network error"));
        xhr.send(file);
      });

      setState({ progress: 100, uploading: false, error: null, storageKey: presign.storage_key });
      return presign.storage_key;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Upload failed";
      setState({ progress: 0, uploading: false, error: message, storageKey: null });
      throw err;
    }
  }

  return { ...state, upload };
}

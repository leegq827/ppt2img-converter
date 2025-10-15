"use client";

import React, { useEffect, useMemo, useState } from "react";
import JSZip from "jszip";
import { useParams } from "next/navigation";
import ProgressBar from "../../../components/ProgressBar";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "";
const GEN_DURATION_KEY_PREFIX = "pptgen:gen_duration:";

function formatDuration(ms: number): string {
  const sec = ms / 1000;
  if (sec >= 60) {
    const m = Math.floor(sec / 60);
    const s = Math.round(sec % 60);
    return `${m}分${s}秒`;
  }
  return `${sec.toFixed(2)}秒`;
}

export default function ResultPage() {
  const params = useParams<{ taskId: string }>();
  const taskId = params?.taskId as string;
  const downloadUrl = useMemo(
    () => `${API_BASE}/api/v1/download/${taskId}`,
    [taskId]
  );
  const [images, setImages] = useState<string[]>([]);
  const [phase, setPhase] = useState<"idle" | "downloading" | "extracting" | "done" | "error">("idle");
  const [progress, setProgress] = useState<number>(0);
  const [error, setError] = useState<string | null>(null);
  const [durationMs, setDurationMs] = useState<number | null>(null);
  const statusUrl = useMemo(() => `${API_BASE}/api/v1/status/${taskId}`, [taskId]);

  useEffect(() => {
    let urls: string[] = [];
    const controller = new AbortController();

    async function run() {
      try {
        // 优先从本地读取“生成阶段总耗时”
        try {
          const localKey = GEN_DURATION_KEY_PREFIX + String(taskId);
          const val = typeof window !== "undefined" ? window.localStorage.getItem(localKey) : null;
          if (val) {
            const ms = Number(val);
            if (!Number.isNaN(ms) && ms > 0) {
              setDurationMs(ms);
            }
          }
        } catch {}

        // 再从后端状态接口读取转换耗时（秒），并转换为毫秒
        try {
          const resStatus = await fetch(statusUrl, { signal: controller.signal });
          if (resStatus.ok) {
            const data = await resStatus.json();
            const d = (data?.task_info?.duration ?? data?.duration) as number | undefined;
            if (typeof d === "number" && d > 0) {
              setDurationMs(Math.round(d * 1000));
            }
          }
        } catch {}

        setPhase("downloading");
        setProgress(0);

        const res = await fetch(downloadUrl, {
          signal: controller.signal,
        });
        if (!res.ok) throw new Error(`下载失败: ${res.status}`);
        const blob = await res.blob();

        setPhase("extracting");
        setProgress(5);
        const zip = await JSZip.loadAsync(blob);
        const files = Object.values(zip.files)
          .filter((f) => /\.png$/i.test(f.name))
          .sort((a, b) => a.name.localeCompare(b.name));

        const total = files.length || 1;
        let done = 0;
        for (const f of files) {
          const fb = await f.async("blob");
          const url = URL.createObjectURL(fb);
          urls.push(url);
          done += 1;
          setProgress(Math.round((done / total) * 100));
        }
        setImages(urls);
        setPhase("done");
        setProgress(100);
      } catch (err: any) {
        console.error(err);
        setPhase("error");
        setError(err?.message || "处理失败");
      }
    }

    run();
    return () => {
      controller.abort();
      // Cleanup object URLs
      urls.forEach((u) => URL.revokeObjectURL(u));
    };
  }, [downloadUrl, statusUrl, taskId]);

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="mx-auto max-w-5xl px-6 py-12">
        <header className="mb-6">
          <h1 className="text-2xl font-bold text-gray-800">生成结果</h1>
          <p className="text-sm text-gray-600 mt-1">任务 ID：{taskId}</p>
          <div className="mt-3 p-3 rounded-lg bg-blue-50 border border-blue-200">
            <span className="text-sm text-gray-600">总耗时：</span>
            <span className="text-lg font-semibold text-blue-700">
              {durationMs != null ? formatDuration(durationMs) : "计时中..."}
            </span>
          </div>
        </header>

        {phase !== "done" && (
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <ProgressBar
              value={progress}
              label={
                phase === "downloading"
                  ? "下载结果压缩包"
                  : phase === "extracting"
                  ? "解压并读取图片"
                  : phase === "error"
                  ? "错误"
                  : "准备中"
              }
            />
            {error && <div className="text-sm text-red-600 mt-3">{error}</div>}
          </div>
        )}

        {phase === "done" && (
          <section>
            <div className="mb-4 text-sm text-gray-600">共 {images.length} 张图片</div>
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
              {images.map((src, idx) => (
                <figure
                  key={src}
                  className="bg-white rounded-lg shadow overflow-hidden"
                >
                  <img src={src} alt={`Slide ${idx + 1}`} className="w-full h-auto" />
                  <figcaption className="p-2 text-xs text-gray-500">
                    Slide {String(idx + 1).padStart(2, "0")}
                  </figcaption>
                </figure>
              ))}
            </div>
          </section>
        )}
      </div>
    </main>
  );
}
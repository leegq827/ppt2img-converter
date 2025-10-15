"use client";

import React, { useRef, useState } from "react";
import { useRouter } from "next/navigation";
import ProgressBar from "./ProgressBar";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "";

export default function UploadForm() {
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [phase, setPhase] = useState<
    "idle" | "uploading" | "converting" | "done" | "error"
  >("idle");
  const [progress, setProgress] = useState<number>(0);
  const [error, setError] = useState<string | null>(null);
  const START_KEY_GLOBAL = "pptgen:start";
  const START_KEY_TASK_PREFIX = "pptgen:start:";
  const GEN_DURATION_KEY_PREFIX = "pptgen:gen_duration:";
  const [genProgress, setGenProgress] = useState<number>(0);
  const genIntervalRef = useRef<number | null>(null);
  const genStartRef = useRef<number | null>(null);
  const [genDurationMs, setGenDurationMs] = useState<number | null>(null);

  function formatDuration(ms: number): string {
    const sec = ms / 1000;
    if (sec >= 60) {
      const m = Math.floor(sec / 60);
      const s = Math.round(sec % 60);
      return `${m}分${s}秒`;
    }
    return `${sec.toFixed(2)}秒`;
  }

  const onSelectFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0] || null;
    setFile(f);
    setError(null);
  };

  const onUpload = async () => {
    if (!file) {
      setError("请先选择 PPT 文件");
      return;
    }
    setPhase("uploading");
    setProgress(0);
    setGenProgress(0);
    setError(null);

    // 清空上一轮的生成计时
    genStartRef.current = null;
    setGenDurationMs(null);

    const form = new FormData();
    form.append("file", file);
    form.append("format", "png");

    // Use XHR to capture upload progress
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE}/api/v1/convert`, true);
    xhr.responseType = "json";

    xhr.upload.onprogress = (evt) => {
      if (evt.lengthComputable) {
        const pct = Math.round((evt.loaded / evt.total) * 100);
        setProgress(pct);
        // 当上传完成（达到100%）时，进入生成阶段并启动生成进度动画
        if (pct >= 100 && phase !== "converting") {
          setPhase("converting");
          if (genIntervalRef.current) {
            clearInterval(genIntervalRef.current);
            genIntervalRef.current = null;
          }
          // 记录生成开始时间（上传完成→开始等待后端生成）
          if (!genStartRef.current) {
            genStartRef.current = Date.now();
          }
          // 生成进度条以平滑动画逐步前进到95%，等待服务器完成
          genIntervalRef.current = window.setInterval(() => {
            setGenProgress((prev) => {
              const next = prev + 1; // 每次+1%
              return next >= 95 ? 95 : next;
            });
          }, 500);
        }
      }
    };

    xhr.onloadstart = () => {
      setPhase("uploading");
    };

    xhr.onload = () => {
      // 服务端返回结果，生成阶段结束
      if (genIntervalRef.current) {
        clearInterval(genIntervalRef.current);
        genIntervalRef.current = null;
      }
      setPhase("converting");
      setGenProgress(95);
      try {
        const res = xhr.response || JSON.parse(xhr.responseText || "{}");
        if (xhr.status >= 200 && xhr.status < 300) {
          const taskId = res?.task_id || res?.taskId;
          if (!taskId) {
            throw new Error("未获取到任务ID");
          }
          // 计算并保存生成阶段总耗时（上传完成→后端返回）
          const endMs = Date.now();
          const startMs = genStartRef.current ?? endMs;
          const durationMs = Math.max(0, endMs - startMs);
          setGenDurationMs(durationMs);
          try {
            if (typeof window !== "undefined") {
              window.localStorage.setItem(
                GEN_DURATION_KEY_PREFIX + String(taskId),
                String(durationMs)
              );
            }
          } catch {}
          setPhase("done");
          setProgress(100);
          setGenProgress(100);
          router.push(`/result/${taskId}`);
        } else {
          throw new Error(res?.error || `转换失败: ${xhr.status}`);
        }
      } catch (err: any) {
        console.error(err);
        setPhase("error");
        setError(err?.message || "上传/转换失败");
        if (genIntervalRef.current) {
          clearInterval(genIntervalRef.current);
          genIntervalRef.current = null;
        }
      }
    };

    xhr.onerror = () => {
      setPhase("error");
      setError("网络错误，无法完成上传/转换");
      if (genIntervalRef.current) {
        clearInterval(genIntervalRef.current);
        genIntervalRef.current = null;
      }
    };

    xhr.send(form);
  };

  const onReset = () => {
    setFile(null);
    setPhase("idle");
    setProgress(0);
    setError(null);
    setGenProgress(0);
    setGenDurationMs(null);
    if (genIntervalRef.current) {
      clearInterval(genIntervalRef.current);
      genIntervalRef.current = null;
    }
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  return (
    <div className="max-w-xl w-full bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold mb-4">上传 PPT 并生成图片</h2>
      <div className="space-y-4">
        <input
          ref={fileInputRef}
          type="file"
          accept=".ppt,.pptx,.odp"
          onChange={onSelectFile}
          className="block w-full text-sm text-gray-700 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
        />
        {file && (
          <div className="text-sm text-gray-600">已选择：{file.name}</div>
        )}
        {phase !== "idle" && (
          <div className="space-y-3">
            <ProgressBar
              value={progress}
              label={
                phase === "uploading"
                  ? "上传进度"
                  : phase === "done"
                  ? "上传完成"
                  : phase === "error"
                  ? "上传出错"
                  : "上传进度"
              }
            />
            <ProgressBar
              value={genProgress}
              label={
                phase === "converting"
                  ? `生成进度（计时中…）`
                  : phase === "done"
                  ? `生成完成（总耗时：${genDurationMs != null ? formatDuration(genDurationMs) : "--"}）`
                  : phase === "error"
                  ? "生成出错"
                  : "生成进度"
              }
            />
          </div>
        )}
        {error && <div className="text-sm text-red-600">{error}</div>}
        <div className="flex gap-3">
          <button
            onClick={onUpload}
            className="inline-flex items-center justify-center rounded-md bg-blue-600 text-white px-4 py-2 text-sm font-medium hover:bg-blue-700 disabled:bg-blue-300"
            disabled={!file || phase === "uploading" || phase === "converting"}
          >
            开始生成
          </button>
          <button
            onClick={onReset}
            className="inline-flex items-center justify-center rounded-md bg-gray-100 text-gray-700 px-4 py-2 text-sm font-medium hover:bg-gray-200"
          >
            重置
          </button>
        </div>
        <p className="text-xs text-gray-500">
          提示：生成完成后会跳转到结果页面展示所有图片。
        </p>
      </div>
    </div>
  );
}
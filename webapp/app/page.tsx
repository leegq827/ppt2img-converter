"use client";

import UploadForm from "../components/UploadForm";

export default function Home() {
  return (
    <main className="min-h-screen bg-gray-50">
      <div className="mx-auto max-w-4xl px-6 py-12">
        <header className="mb-8">
          <h1 className="text-2xl font-bold text-gray-800">PPT 转图片生成器</h1>
          <p className="text-sm text-gray-600 mt-1">
            上传 PPT，实时查看进度，生成完成后查看画廊。
          </p>
        </header>
        <UploadForm />
      </div>
    </main>
  );
}

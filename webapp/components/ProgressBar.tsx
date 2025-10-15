"use client";

import React from "react";

type ProgressBarProps = {
  value: number; // 0-100
  label?: string;
};

export default function ProgressBar({ value, label }: ProgressBarProps) {
  const clamped = Math.max(0, Math.min(100, Math.round(value)));
  return (
    <div className="w-full">
      {label && (
        <div className="mb-2 text-sm text-gray-600">{label}</div>
      )}
      <div className="w-full h-2 bg-gray-200 rounded">
        <div
          className="h-2 bg-blue-600 rounded transition-all"
          style={{ width: `${clamped}%` }}
        />
      </div>
      <div className="mt-1 text-xs text-gray-500">{clamped}%</div>
    </div>
  );
}
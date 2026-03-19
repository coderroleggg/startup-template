"use client";

import { useTranslations } from "next-intl";

type JobStatus = "queued" | "in_progress" | "completed" | "failed" | "cancelled";

interface JobStatusBadgeProps {
  status: JobStatus;
}

const statusStyles: Record<JobStatus, string> = {
  queued: "text-text-muted bg-surface-lighter border-border",
  in_progress: "text-secondary bg-secondary/10 border-secondary/20",
  completed: "text-success bg-success/10 border-success/20",
  failed: "text-danger bg-danger/10 border-danger/20",
  cancelled: "text-text-muted bg-surface-lighter border-border",
};

const statusDots: Record<JobStatus, string> = {
  queued: "bg-text-muted",
  in_progress: "bg-secondary animate-pulse",
  completed: "bg-success",
  failed: "bg-danger",
  cancelled: "bg-text-muted",
};

export default function JobStatusBadge({ status }: JobStatusBadgeProps) {
  const t = useTranslations("jobs.status");

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-medium rounded-lg border ${statusStyles[status]}`}
    >
      <span className={`w-1.5 h-1.5 rounded-full ${statusDots[status]}`} />
      {t(status)}
    </span>
  );
}

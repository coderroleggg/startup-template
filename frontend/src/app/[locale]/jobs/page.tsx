"use client";

import { useState, useEffect } from "react";
import { useTranslations } from "next-intl";
import { Link } from "@/i18n/navigation";
import { motion } from "framer-motion";
import AnimatedSection from "@/components/AnimatedSection";
import JobStatusBadge from "@/components/JobStatusBadge";
import { apiClient, type PaginatedResponse, toNumber } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";

interface Job {
  id: string;
  type: string;
  status: "queued" | "in_progress" | "completed" | "failed" | "cancelled";
  created_at: string;
  updated_at: string;
  required_credits: number;
}

interface RawJob extends Omit<Job, "required_credits"> {
  required_credits: number | string | null;
}

export default function JobsPage() {
  const t = useTranslations("jobs");
  const tc = useTranslations("common");
  const { isAuthenticated, isLoading: authLoading } = useAuth();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isAuthenticated) return;

    async function load() {
      setLoading(true);
      const result = await apiClient.get<PaginatedResponse<RawJob>>("/jobs");
      if (result.data) {
        setJobs(
          result.data.items.map((job) => ({
            ...job,
            required_credits: toNumber(job.required_credits),
          }))
        );
      }
      setLoading(false);
    }

    load();
  }, [isAuthenticated]);

  if (!authLoading && !isAuthenticated) {
    return (
      <div className="py-24">
        <div className="max-w-md mx-auto px-4 text-center">
          <AnimatedSection>
            <div className="glass rounded-2xl p-12">
              <div className="w-16 h-16 rounded-2xl bg-primary/10 flex items-center justify-center mx-auto mb-6">
                <svg className="w-8 h-8 text-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                </svg>
              </div>
              <h2 className="text-2xl font-bold text-text-primary mb-3">
                {tc("login")}
              </h2>
              <Link
                href="/login"
                className="inline-flex px-6 py-3 bg-primary text-white font-semibold rounded-xl hover:bg-primary-light transition-colors"
              >
                {tc("login")}
              </Link>
            </div>
          </AnimatedSection>
        </div>
      </div>
    );
  }

  return (
    <div className="py-16 sm:py-24">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        <AnimatedSection className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-10">
          <div>
            <h1 className="text-3xl sm:text-4xl font-extrabold text-text-primary mb-2">
              {t("title")}
            </h1>
            <p className="text-text-muted">{t("subtitle")}</p>
          </div>
          <button className="flex items-center gap-2 px-5 py-3 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/20 transition-all cursor-pointer">
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
            {t("createNew")}
          </button>
        </AnimatedSection>

        <AnimatedSection delay={0.1}>
          <div className="glass rounded-2xl overflow-hidden">
            {loading ? (
              <div className="py-16 text-center text-text-muted">
                {tc("loading")}
              </div>
            ) : jobs.length === 0 ? (
              <div className="py-16 text-center">
                <div className="w-16 h-16 rounded-2xl bg-surface-lighter flex items-center justify-center mx-auto mb-4">
                  <svg className="w-8 h-8 text-text-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
                  </svg>
                </div>
                <p className="text-text-muted">{t("noJobs")}</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-border">
                      <th className="text-left py-4 px-6 text-xs font-semibold text-text-muted uppercase tracking-wider">
                        {t("columns.id")}
                      </th>
                      <th className="text-left py-4 px-6 text-xs font-semibold text-text-muted uppercase tracking-wider">
                        {t("columns.type")}
                      </th>
                      <th className="text-left py-4 px-6 text-xs font-semibold text-text-muted uppercase tracking-wider">
                        {t("columns.status")}
                      </th>
                      <th className="text-left py-4 px-6 text-xs font-semibold text-text-muted uppercase tracking-wider">
                        {t("columns.created")}
                      </th>
                      <th className="text-right py-4 px-6 text-xs font-semibold text-text-muted uppercase tracking-wider">
                        {t("columns.cost")}
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {jobs.map((job, i) => (
                      <motion.tr
                        key={job.id}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: i * 0.03 }}
                        className="border-b border-border/50 hover:bg-surface-lighter/50 transition-colors cursor-pointer"
                      >
                        <td className="py-4 px-6 text-sm font-mono text-text-muted">
                          {job.id.slice(0, 8)}...
                        </td>
                        <td className="py-4 px-6 text-sm text-text-secondary font-medium">
                          {job.type}
                        </td>
                        <td className="py-4 px-6">
                          <JobStatusBadge status={job.status} />
                        </td>
                        <td className="py-4 px-6 text-sm text-text-muted">
                          {new Date(job.created_at).toLocaleDateString()}
                        </td>
                        <td className="py-4 px-6 text-sm text-text-secondary font-semibold text-right">
                          {job.required_credits?.toFixed(2) || "0.00"}
                        </td>
                      </motion.tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </AnimatedSection>
      </div>
    </div>
  );
}

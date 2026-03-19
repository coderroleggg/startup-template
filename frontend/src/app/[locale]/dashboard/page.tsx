"use client";

import { useState, useEffect } from "react";
import { useTranslations } from "next-intl";
import { Link } from "@/i18n/navigation";
import { motion } from "framer-motion";
import AnimatedSection from "@/components/AnimatedSection";
import TransactionTable, { type Transaction } from "@/components/TransactionTable";
import JobStatusBadge from "@/components/JobStatusBadge";
import { apiClient, type PaginatedResponse, toNumber } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";

interface Job {
  id: string;
  type: string;
  status: "queued" | "in_progress" | "completed" | "failed" | "cancelled";
  created_at: string;
  required_credits: number;
}

interface RawJob extends Omit<Job, "required_credits"> {
  required_credits: number | string | null;
}

interface RawTransaction extends Omit<Transaction, "amount"> {
  amount: number | string;
}

interface DashboardStats {
  total_jobs: number;
  completed_jobs: number;
  active_jobs: number;
  total_spent: number;
}

export default function DashboardPage() {
  const t = useTranslations("dashboard");
  const tc = useTranslations("common");
  const { user, isAuthenticated, isLoading: authLoading } = useAuth();
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [stats, setStats] = useState<DashboardStats>({
    total_jobs: 0,
    completed_jobs: 0,
    active_jobs: 0,
    total_spent: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isAuthenticated) return;

    async function load() {
      setLoading(true);
      const [txResult, jobsResult] = await Promise.all([
        apiClient.get<PaginatedResponse<RawTransaction>>("/transactions?per_page=5"),
        apiClient.get<PaginatedResponse<RawJob>>("/jobs?per_page=5"),
      ]);

      if (txResult.data) {
        setTransactions(
          txResult.data.items.map((tx) => ({
            ...tx,
            amount: toNumber(tx.amount),
          }))
        );
      }

      if (jobsResult.data) {
        const all = jobsResult.data.items.map((job) => ({
          ...job,
          required_credits: toNumber(job.required_credits),
        }));
        setJobs(all);
        setStats({
          total_jobs: all.length,
          completed_jobs: all.filter((j) => j.status === "completed").length,
          active_jobs: all.filter((j) => j.status === "in_progress" || j.status === "queued").length,
          total_spent: all.reduce((sum, j) => sum + j.required_credits, 0),
        });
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

  const statCards = [
    {
      key: "totalJobs",
      value: stats.total_jobs,
      icon: (
        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
        </svg>
      ),
      color: "from-primary/20 to-primary/5 text-primary",
    },
    {
      key: "completedJobs",
      value: stats.completed_jobs,
      icon: (
        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
      color: "from-success/20 to-success/5 text-success",
    },
    {
      key: "activeJobs",
      value: stats.active_jobs,
      icon: (
        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg>
      ),
      color: "from-secondary/20 to-secondary/5 text-secondary",
    },
    {
      key: "totalSpent",
      value: stats.total_spent.toFixed(1),
      icon: (
        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      ),
      color: "from-warning/20 to-warning/5 text-warning",
    },
  ];

  return (
    <div className="py-16 sm:py-24">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Welcome + Balance */}
        <AnimatedSection className="mb-10">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div>
              <h1 className="text-3xl sm:text-4xl font-extrabold text-text-primary mb-1">
                {t("title")}
              </h1>
              <p className="text-text-muted">{t("welcome")}</p>
            </div>
            <div className="glass rounded-2xl p-6 text-center min-w-[180px]">
              <p className="text-xs text-text-muted uppercase tracking-wider mb-1">
                {t("balance")}
              </p>
              <p className="text-4xl font-extrabold gradient-text">
                {user?.available_credits?.toFixed(1) || "0.0"}
              </p>
            </div>
          </div>
        </AnimatedSection>

        {/* Stats Grid */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-10">
          {statCards.map((stat, i) => (
            <AnimatedSection key={stat.key} delay={i * 0.05}>
              <div className="glass rounded-2xl p-5">
                <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${stat.color} flex items-center justify-center mb-3`}>
                  {stat.icon}
                </div>
                <p className="text-2xl font-bold text-text-primary">
                  {stat.value}
                </p>
                <p className="text-xs text-text-muted mt-1">
                  {t(`stats.${stat.key}`)}
                </p>
              </div>
            </AnimatedSection>
          ))}
        </div>

        {/* Quick Actions */}
        <AnimatedSection delay={0.2} className="mb-10">
          <h2 className="text-lg font-bold text-text-primary mb-4">
            {t("quickActions")}
          </h2>
          <div className="flex flex-wrap gap-3">
            <Link
              href="/jobs"
              className="flex items-center gap-2 px-5 py-3 glass rounded-xl text-sm font-medium text-text-secondary hover:text-primary hover:border-primary/30 transition-colors"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
              </svg>
              {t("newJob")}
            </Link>
            <Link
              href="/top-up"
              className="flex items-center gap-2 px-5 py-3 bg-gradient-to-r from-primary to-primary-light text-white rounded-xl text-sm font-semibold hover:shadow-lg hover:shadow-primary/20 transition-all"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8V7m0 1v8m0 0v1" />
              </svg>
              {t("topUpCredits")}
            </Link>
          </div>
        </AnimatedSection>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Recent Transactions */}
          <AnimatedSection delay={0.3}>
            <div className="glass rounded-2xl overflow-hidden">
              <div className="flex items-center justify-between p-6 pb-0">
                <h2 className="text-lg font-bold text-text-primary">
                  {t("recentTransactions")}
                </h2>
                <Link
                  href="/transactions"
                  className="text-xs text-primary hover:text-primary-light transition-colors font-medium"
                >
                  {t("viewAllTransactions")}
                </Link>
              </div>
              <div className="p-4">
                {loading ? (
                  <div className="py-8 text-center text-text-muted">
                    {tc("loading")}
                  </div>
                ) : transactions.length === 0 ? (
                  <div className="py-8 text-center text-text-muted">
                    {t("noTransactions")}
                  </div>
                ) : (
                  <TransactionTable transactions={transactions} compact />
                )}
              </div>
            </div>
          </AnimatedSection>

          {/* Recent Jobs */}
          <AnimatedSection delay={0.4}>
            <div className="glass rounded-2xl overflow-hidden">
              <div className="flex items-center justify-between p-6 pb-0">
                <h2 className="text-lg font-bold text-text-primary">
                  {t("recentJobs")}
                </h2>
                <Link
                  href="/jobs"
                  className="text-xs text-primary hover:text-primary-light transition-colors font-medium"
                >
                  {t("viewAllJobs")}
                </Link>
              </div>
              <div className="p-4">
                {loading ? (
                  <div className="py-8 text-center text-text-muted">
                    {tc("loading")}
                  </div>
                ) : jobs.length === 0 ? (
                  <div className="py-8 text-center text-text-muted">
                    {t("noJobs")}
                  </div>
                ) : (
                  <div className="space-y-2">
                    {jobs.map((job) => (
                      <div
                        key={job.id}
                        className="flex items-center justify-between py-3 px-4 rounded-xl hover:bg-surface-lighter/50 transition-colors"
                      >
                        <div className="flex items-center gap-3">
                          <div className="text-sm">
                            <span className="font-medium text-text-primary">
                              {job.type}
                            </span>
                            <span className="text-text-muted ml-2 text-xs">
                              {new Date(job.created_at).toLocaleDateString()}
                            </span>
                          </div>
                        </div>
                        <JobStatusBadge status={job.status} />
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </AnimatedSection>
        </div>
      </div>
    </div>
  );
}

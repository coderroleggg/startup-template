"use client";

import { useState, useEffect } from "react";
import { useTranslations } from "next-intl";
import AnimatedSection from "@/components/AnimatedSection";
import TransactionTable, { type Transaction } from "@/components/TransactionTable";
import { apiClient, type PaginatedResponse, toNumber } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { Link } from "@/i18n/navigation";

interface RawTransaction extends Omit<Transaction, "amount"> {
  amount: number | string;
}

export default function TransactionsPage() {
  const t = useTranslations("transactions");
  const tc = useTranslations("common");
  const { isAuthenticated, isLoading: authLoading } = useAuth();
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<"all" | "income" | "expenses">("all");
  const [page, setPage] = useState(1);
  const perPage = 20;

  useEffect(() => {
    if (!isAuthenticated) return;

    async function load() {
      setLoading(true);
      const result = await apiClient.get<PaginatedResponse<RawTransaction>>(
        `/transactions?page=${page}&per_page=${perPage}`
      );
      if (result.data) {
        setTransactions(
          result.data.items.map((tx) => ({
            ...tx,
            amount: toNumber(tx.amount),
          }))
        );
      }
      setLoading(false);
    }

    load();
  }, [isAuthenticated, page]);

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

  const filtered = transactions.filter((tx) => {
    if (filter === "income") return tx.amount > 0;
    if (filter === "expenses") return tx.amount < 0;
    return true;
  });

  return (
    <div className="py-16 sm:py-24">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        <AnimatedSection className="mb-10">
          <h1 className="text-3xl sm:text-4xl font-extrabold text-text-primary mb-3">
            {t("title")}
          </h1>
          <p className="text-text-muted">{t("subtitle")}</p>
        </AnimatedSection>

        {/* Filters */}
        <AnimatedSection delay={0.1} className="mb-6">
          <div className="flex gap-2">
            {(["all", "income", "expenses"] as const).map((f) => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={`px-4 py-2 text-sm font-medium rounded-xl transition-colors cursor-pointer ${
                  filter === f
                    ? "bg-primary text-white"
                    : "bg-surface-lighter text-text-secondary hover:text-text-primary border border-border"
                }`}
              >
                {t(`filters.${f}`)}
              </button>
            ))}
          </div>
        </AnimatedSection>

        <AnimatedSection delay={0.2}>
          <div className="glass rounded-2xl overflow-hidden">
            {loading ? (
              <div className="py-16 text-center text-text-muted">
                {tc("loading")}
              </div>
            ) : (
              <TransactionTable transactions={filtered} />
            )}
          </div>
        </AnimatedSection>

        {/* Pagination */}
        {!loading && transactions.length > 0 && (
          <AnimatedSection delay={0.3} className="mt-6 flex justify-center gap-3">
            <button
              onClick={() => setPage(Math.max(1, page - 1))}
              disabled={page === 1}
              className="px-4 py-2 text-sm font-medium rounded-xl border border-border text-text-secondary hover:text-text-primary disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer transition-colors"
            >
              {tc("previous")}
            </button>
            <span className="px-4 py-2 text-sm font-medium text-text-muted">
              {page}
            </span>
            <button
              onClick={() => setPage(page + 1)}
              disabled={transactions.length < perPage}
              className="px-4 py-2 text-sm font-medium rounded-xl border border-border text-text-secondary hover:text-text-primary disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer transition-colors"
            >
              {tc("next")}
            </button>
          </AnimatedSection>
        )}
      </div>
    </div>
  );
}

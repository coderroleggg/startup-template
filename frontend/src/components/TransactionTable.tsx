"use client";

import { useTranslations } from "next-intl";

export interface Transaction {
  id: number;
  type: "PURCHASED" | "JOB" | "BONUS" | "REGULAR" | "REFUND";
  description: string;
  amount: number;
  job_id?: string;
  created_at: string;
}

interface TransactionTableProps {
  transactions: Transaction[];
  compact?: boolean;
}

const typeColorMap: Record<string, string> = {
  PURCHASED: "text-success bg-success/10 border-success/20",
  JOB: "text-warning bg-warning/10 border-warning/20",
  BONUS: "text-primary-light bg-primary/10 border-primary/20",
  REGULAR: "text-text-muted bg-surface-lighter border-border",
  REFUND: "text-secondary bg-secondary/10 border-secondary/20",
};

export default function TransactionTable({
  transactions,
  compact = false,
}: TransactionTableProps) {
  const t = useTranslations("transactions");

  if (transactions.length === 0) {
    return (
      <div className="text-center py-12 text-text-muted">
        {t("noTransactions")}
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full">
        <thead>
          <tr className="border-b border-border">
            <th className="text-left py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wider">
              {t("date")}
            </th>
            <th className="text-left py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wider">
              {t("type")}
            </th>
            {!compact && (
              <th className="text-left py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wider">
                {t("description")}
              </th>
            )}
            <th className="text-right py-3 px-4 text-xs font-semibold text-text-muted uppercase tracking-wider">
              {t("amount")}
            </th>
          </tr>
        </thead>
        <tbody>
          {transactions.map((tx) => (
            <tr
              key={tx.id}
              className="border-b border-border/50 hover:bg-surface-lighter/50 transition-colors"
            >
              <td className="py-3 px-4 text-sm text-text-secondary">
                {new Date(tx.created_at).toLocaleDateString()}
              </td>
              <td className="py-3 px-4">
                <span
                  className={`inline-flex px-2.5 py-1 text-xs font-medium rounded-lg border ${
                    typeColorMap[tx.type] || typeColorMap.REGULAR
                  }`}
                >
                  {t(`types.${tx.type}`)}
                </span>
              </td>
              {!compact && (
                <td className="py-3 px-4 text-sm text-text-secondary max-w-[200px] truncate">
                  {tx.description}
                </td>
              )}
              <td
                className={`py-3 px-4 text-sm font-semibold text-right ${
                  tx.amount > 0 ? "text-success" : "text-warning"
                }`}
              >
                {tx.amount > 0 ? "+" : ""}
                {tx.amount.toFixed(2)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

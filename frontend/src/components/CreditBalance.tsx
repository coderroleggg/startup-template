"use client";

import { useTranslations } from "next-intl";
import { Link } from "@/i18n/navigation";

interface CreditBalanceProps {
  credits: number;
}

export default function CreditBalance({ credits }: CreditBalanceProps) {
  const t = useTranslations("common");

  return (
    <Link
      href="/top-up"
      className="flex items-center gap-2 px-3 py-2 rounded-xl border border-border hover:border-primary/40 transition-colors group"
    >
      <div className="w-5 h-5 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
        <svg
          className="w-3 h-3 text-white"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2.5}
            d="M12 6v12m-3-2.818l.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
          />
        </svg>
      </div>
      <span className="text-sm font-semibold text-text-primary group-hover:text-primary transition-colors">
        {credits.toFixed(1)}
      </span>
      <span className="text-xs text-text-muted">{t("credits")}</span>
    </Link>
  );
}

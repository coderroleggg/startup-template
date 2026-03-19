"use client";

import { useState } from "react";
import { useTranslations, useLocale } from "next-intl";
import AnimatedSection from "@/components/AnimatedSection";
import PricingCard from "@/components/PricingCard";
import CurrencySelector from "@/components/CurrencySelector";
import { apiClient } from "@/lib/api";
import { useAuth } from "@/lib/hooks/useAuth";
import { Link } from "@/i18n/navigation";
import { useAnalytics } from "@/lib/hooks/useAnalytics";

const plans = [
  { tier: "starter" as const, credits: 5, priceUSD: 500, priceRUB: 50000 },
  { tier: "pro" as const, credits: 30, priceUSD: 2500, priceRUB: 250000 },
  { tier: "business" as const, credits: 160, priceUSD: 9900, priceRUB: 990000 },
];

export default function TopUpPage() {
  const t = useTranslations("topUp");
  const tc = useTranslations("common");
  const locale = useLocale();
  const analytics = useAnalytics();
  const { isAuthenticated, isLoading } = useAuth();
  const [currency, setCurrency] = useState<"USD" | "RUB">(
    locale === "ru" ? "RUB" : "USD"
  );
  const [loading, setLoading] = useState<string | null>(null);

  async function handleBuy(tier: string, credits: number) {
    setLoading(tier);
    analytics.purchaseClick(tier);

    const plan = plans.find((p) => p.tier === tier);
    if (!plan) return;

    const amount = currency === "USD" ? plan.priceUSD : plan.priceRUB;

    const result = await apiClient.post<{ confirmation_url: string }>(
      "/payments/generate-link",
      {
        currency,
        amount,
        credits,
        plan: tier,
      }
    );

    if (result.data?.confirmation_url) {
      window.location.href = result.data.confirmation_url;
    }

    setLoading(null);
  }

  if (!isLoading && !isAuthenticated) {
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
              <p className="text-text-muted mb-6">
                You need to be logged in to purchase credits.
              </p>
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
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <AnimatedSection className="text-center mb-12">
          <h1 className="text-4xl sm:text-5xl font-extrabold text-text-primary mb-4">
            {t("title")}
          </h1>
          <p className="text-lg text-text-muted max-w-xl mx-auto mb-8">
            {t("subtitle")}
          </p>
          <div className="flex items-center justify-center gap-3">
            <span className="text-sm text-text-muted">
              {t("selectCurrency")}:
            </span>
            <CurrencySelector currency={currency} onChange={setCurrency} />
          </div>
        </AnimatedSection>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto">
          {plans.map((plan, i) => (
            <AnimatedSection key={plan.tier} delay={i * 0.1}>
              <PricingCard
                tier={plan.tier}
                currency={currency}
                popular={plan.tier === "pro"}
                onBuy={() => handleBuy(plan.tier, plan.credits)}
                buttonLabel={
                  loading === plan.tier ? t("processing") : t("buyButton")
                }
              />
            </AnimatedSection>
          ))}
        </div>
      </div>
    </div>
  );
}

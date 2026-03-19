"use client";

import { useState } from "react";
import { useTranslations, useLocale } from "next-intl";
import { useRouter } from "@/i18n/navigation";
import { motion } from "framer-motion";
import AnimatedSection from "@/components/AnimatedSection";
import PricingCard from "@/components/PricingCard";
import CurrencySelector from "@/components/CurrencySelector";

const costItems = [
  "textGeneration",
  "imageGeneration",
  "videoGeneration",
  "audioTranscription",
  "dataAnalysis",
  "apiCall",
] as const;

export default function PricingPage() {
  const t = useTranslations("pricing");
  const locale = useLocale();
  const router = useRouter();
  const [currency, setCurrency] = useState<"USD" | "RUB">(
    locale === "ru" ? "RUB" : "USD"
  );

  return (
    <div className="py-16 sm:py-24">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <AnimatedSection className="text-center mb-12">
          <h1 className="text-4xl sm:text-5xl font-extrabold text-text-primary mb-4">
            {t("title")}
          </h1>
          <p className="text-lg text-text-muted max-w-xl mx-auto mb-8">
            {t("subtitle")}
          </p>
          <CurrencySelector currency={currency} onChange={setCurrency} />
        </AnimatedSection>

        {/* Pricing Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-5xl mx-auto mb-24">
          <AnimatedSection delay={0}>
            <PricingCard
              tier="starter"
              currency={currency}
              onBuy={() => router.push("/top-up")}
            />
          </AnimatedSection>
          <AnimatedSection delay={0.1}>
            <PricingCard
              tier="pro"
              currency={currency}
              popular
              onBuy={() => router.push("/top-up")}
            />
          </AnimatedSection>
          <AnimatedSection delay={0.2}>
            <PricingCard
              tier="business"
              currency={currency}
              onBuy={() => router.push("/top-up")}
            />
          </AnimatedSection>
        </div>

        {/* Cost Breakdown */}
        <AnimatedSection>
          <div className="max-w-3xl mx-auto">
            <div className="text-center mb-10">
              <h2 className="text-2xl sm:text-3xl font-extrabold text-text-primary mb-3">
                {t("costBreakdown.title")}
              </h2>
              <p className="text-text-muted">
                {t("costBreakdown.subtitle")}
              </p>
            </div>

            <div className="glass rounded-2xl overflow-hidden">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left py-4 px-6 text-xs font-semibold text-text-muted uppercase tracking-wider">
                      {t("costBreakdown.operation")}
                    </th>
                    <th className="text-right py-4 px-6 text-xs font-semibold text-text-muted uppercase tracking-wider">
                      {t("costBreakdown.cost")}
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {costItems.map((item, i) => (
                    <motion.tr
                      key={item}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: i * 0.05 }}
                      className="border-b border-border/50 hover:bg-surface-lighter/50 transition-colors"
                    >
                      <td className="py-4 px-6 text-sm text-text-secondary">
                        {t(`costBreakdown.items.${item}.name`)}
                      </td>
                      <td className="py-4 px-6 text-sm font-semibold text-primary text-right">
                        {t(`costBreakdown.items.${item}.cost`)} credits
                      </td>
                    </motion.tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </AnimatedSection>
      </div>
    </div>
  );
}

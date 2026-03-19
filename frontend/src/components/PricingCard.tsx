"use client";

import { useTranslations } from "next-intl";
import { motion } from "framer-motion";

interface PricingCardProps {
  tier: "starter" | "pro" | "business";
  currency: "USD" | "RUB";
  popular?: boolean;
  onBuy?: () => void;
  buttonLabel?: string;
  disabled?: boolean;
}

export default function PricingCard({
  tier,
  currency,
  popular = false,
  onBuy,
  buttonLabel,
  disabled = false,
}: PricingCardProps) {
  const t = useTranslations("pricing");

  const price = currency === "USD"
    ? t(`${tier}.priceUSD`)
    : t(`${tier}.priceRUB`);

  const features = t.raw(`${tier}.features`) as string[];

  return (
    <motion.div
      whileHover={{ y: -4, scale: 1.02 }}
      transition={{ type: "spring", stiffness: 300, damping: 20 }}
      className={`relative rounded-2xl p-px ${
        popular
          ? "bg-gradient-to-b from-primary via-secondary/50 to-primary/20"
          : "bg-gradient-to-b from-border to-transparent"
      }`}
    >
      {popular && (
        <div className="absolute -top-3.5 left-1/2 -translate-x-1/2 px-4 py-1 bg-gradient-to-r from-primary to-secondary text-white text-xs font-bold rounded-full uppercase tracking-wider">
          {t("popular")}
        </div>
      )}

      <div
        className={`rounded-2xl p-8 h-full flex flex-col ${
          popular ? "bg-surface" : "bg-surface/80"
        }`}
      >
        <div className="mb-6">
          <h3 className="text-xl font-bold text-text-primary mb-1">
            {t(`${tier}.name`)}
          </h3>
          <p className="text-sm text-text-muted">
            {t(`${tier}.description`)}
          </p>
        </div>

        <div className="mb-6">
          <div className="flex items-baseline gap-1">
            <span className="text-4xl font-extrabold text-text-primary">
              {price}
            </span>
          </div>
          <p className="text-sm text-text-muted mt-1">
            {t(`${tier}.credits`)}
          </p>
        </div>

        <ul className="flex-1 space-y-3 mb-8">
          {features.map((feature, i) => (
            <li key={i} className="flex items-start gap-3">
              <svg
                className={`w-5 h-5 mt-0.5 shrink-0 ${
                  popular ? "text-secondary" : "text-primary"
                }`}
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M5 13l4 4L19 7"
                />
              </svg>
              <span className="text-sm text-text-secondary">{feature}</span>
            </li>
          ))}
        </ul>

        <button
          onClick={onBuy}
          disabled={disabled}
          className={`w-full py-3.5 px-6 rounded-xl font-semibold text-sm transition-all ${
            popular
              ? "bg-gradient-to-r from-primary to-primary-light text-white hover:shadow-lg hover:shadow-primary/25"
              : "bg-surface-lighter text-text-primary border border-border hover:border-primary/40 hover:text-primary"
          } ${disabled ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}`}
        >
          {buttonLabel || (popular ? t("buyNow") : t("getStarted"))}
        </button>
      </div>
    </motion.div>
  );
}

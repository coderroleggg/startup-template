"use client";

import { motion } from "framer-motion";

interface CurrencySelectorProps {
  currency: "USD" | "RUB";
  onChange: (currency: "USD" | "RUB") => void;
}

export default function CurrencySelector({
  currency,
  onChange,
}: CurrencySelectorProps) {
  return (
    <div className="inline-flex items-center rounded-xl border border-border p-1 bg-surface">
      {(["USD", "RUB"] as const).map((c) => (
        <button
          key={c}
          onClick={() => onChange(c)}
          className={`relative px-4 py-2 text-sm font-medium rounded-lg transition-colors cursor-pointer ${
            currency === c ? "text-white" : "text-text-muted hover:text-text-secondary"
          }`}
        >
          {currency === c && (
            <motion.div
              layoutId="currency-selector"
              className="absolute inset-0 bg-primary rounded-lg"
              transition={{ type: "spring", bounce: 0.2, duration: 0.4 }}
            />
          )}
          <span className="relative z-10">
            {c === "USD" ? "$ USD" : "\u20BD RUB"}
          </span>
        </button>
      ))}
    </div>
  );
}

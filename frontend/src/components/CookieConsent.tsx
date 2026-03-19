"use client";

import { useState, useEffect, useCallback } from "react";
import { useTranslations } from "next-intl";
import { motion, AnimatePresence } from "framer-motion";

const CONSENT_KEY = "cookie-consent";

export function getConsentStatus(): "accepted" | "rejected" | null {
  if (typeof window === "undefined") return null;
  const val = localStorage.getItem(CONSENT_KEY);
  if (val === "accepted" || val === "rejected") return val;
  return null;
}

export function onConsentChange(
  callback: (status: "accepted" | "rejected" | null) => void
): () => void {
  const handler = (e: StorageEvent) => {
    if (e.key === CONSENT_KEY) {
      callback(e.newValue as "accepted" | "rejected" | null);
    }
  };

  const customHandler = () => {
    callback(getConsentStatus());
  };

  window.addEventListener("storage", handler);
  window.addEventListener("consent-change", customHandler);

  return () => {
    window.removeEventListener("storage", handler);
    window.removeEventListener("consent-change", customHandler);
  };
}

function setConsent(value: "accepted" | "rejected") {
  localStorage.setItem(CONSENT_KEY, value);
  window.dispatchEvent(new CustomEvent("consent-change"));
}

export default function CookieConsent() {
  const t = useTranslations("common");
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (getConsentStatus() === null) {
      setVisible(true);
    }
  }, []);

  const handleAccept = useCallback(() => {
    setConsent("accepted");
    setVisible(false);
  }, []);

  const handleReject = useCallback(() => {
    setConsent("rejected");
    setVisible(false);
  }, []);

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          initial={{ y: 100, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: 100, opacity: 0 }}
          transition={{ type: "spring", damping: 25, stiffness: 300 }}
          className="fixed bottom-4 left-4 right-4 md:left-auto md:right-6 md:bottom-6 md:max-w-md z-50"
        >
          <div className="glass-strong rounded-2xl p-6 shadow-2xl">
            <p className="text-sm text-text-secondary mb-4 leading-relaxed">
              {t("cookieConsent")}
            </p>
            <div className="flex gap-3">
              <button
                onClick={handleReject}
                className="flex-1 px-4 py-2.5 text-sm font-medium text-text-secondary border border-border rounded-xl hover:bg-surface-lighter transition-colors cursor-pointer"
              >
                {t("rejectCookies")}
              </button>
              <button
                onClick={handleAccept}
                className="flex-1 px-4 py-2.5 text-sm font-medium text-white bg-primary rounded-xl hover:bg-primary-light transition-colors cursor-pointer"
              >
                {t("acceptCookies")}
              </button>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

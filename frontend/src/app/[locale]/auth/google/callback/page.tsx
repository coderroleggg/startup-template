"use client";

import { Suspense, useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import { useRouter } from "@/i18n/navigation";
import { useTranslations } from "next-intl";
import { motion } from "framer-motion";
import { exchangeGoogleCode } from "@/lib/auth";
import { useAnalytics } from "@/lib/hooks/useAnalytics";
import { Link } from "@/i18n/navigation";

function CallbackContent() {
  const t = useTranslations("auth");
  const tc = useTranslations("common");
  const router = useRouter();
  const analytics = useAnalytics();
  const searchParams = useSearchParams();
  const [error, setError] = useState("");

  useEffect(() => {
    const code = searchParams.get("code");
    if (!code) {
      setError("No authorization code received");
      return;
    }

    async function exchange() {
      const result = await exchangeGoogleCode(code!);
      if (result.success) {
        analytics.signupCompleted("google");
        analytics.loginCompleted("google");
        router.push("/dashboard");
      } else {
        setError(result.error || "Authentication failed");
      }
    }

    exchange();
  }, [searchParams, router, analytics]);

  return (
    <div className="glass rounded-3xl p-8 sm:p-10 text-center">
      {error ? (
        <>
          <div className="w-14 h-14 rounded-2xl bg-danger/20 flex items-center justify-center mx-auto mb-5">
            <svg
              className="w-7 h-7 text-danger"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </div>
          <h1 className="text-xl font-bold text-text-primary mb-2">
            {tc("error")}
          </h1>
          <p className="text-sm text-text-muted mb-6">{error}</p>
          <Link
            href="/login"
            className="inline-block px-6 py-3 text-sm font-semibold text-white bg-primary rounded-xl hover:bg-primary-light transition-colors"
          >
            {t("backToLogin")}
          </Link>
        </>
      ) : (
        <>
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center mx-auto mb-5 animate-pulse">
            <svg
              className="w-7 h-7 text-white"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M13 10V3L4 14h7v7l9-11h-7z"
              />
            </svg>
          </div>
          <h1 className="text-xl font-bold text-text-primary mb-2">
            {t("signingIn")}
          </h1>
          <p className="text-sm text-text-muted">{tc("loading")}</p>
        </>
      )}
    </div>
  );
}

function CallbackFallback() {
  const t = useTranslations("auth");
  const tc = useTranslations("common");

  return (
    <div className="glass rounded-3xl p-8 sm:p-10 text-center">
      <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-primary to-secondary flex items-center justify-center mx-auto mb-5 animate-pulse">
        <svg
          className="w-7 h-7 text-white"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M13 10V3L4 14h7v7l9-11h-7z"
          />
        </svg>
      </div>
      <h1 className="text-xl font-bold text-text-primary mb-2">
        {t("signingIn")}
      </h1>
      <p className="text-sm text-text-muted">{tc("loading")}</p>
    </div>
  );
}

export default function GoogleCallbackPage() {
  return (
    <div className="min-h-[80vh] flex items-center justify-center py-16 px-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="w-full max-w-md"
      >
        <Suspense fallback={<CallbackFallback />}>
          <CallbackContent />
        </Suspense>
      </motion.div>
    </div>
  );
}

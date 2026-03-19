"use client";

import { useTranslations } from "next-intl";
import { Link } from "@/i18n/navigation";

export default function Footer() {
  const t = useTranslations("footer");
  const tc = useTranslations("common");

  return (
    <footer className="border-t border-border bg-surface/50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Brand */}
          <div className="md:col-span-1">
            <Link href="/" className="flex items-center gap-2.5 mb-4">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-secondary flex items-center justify-center">
                <svg
                  className="w-4.5 h-4.5 text-white"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2.5}
                    d="M13 10V3L4 14h7v7l9-11h-7z"
                  />
                </svg>
              </div>
              <span className="text-lg font-bold text-text-primary">
                Credi<span className="text-primary">Flow</span>
              </span>
            </Link>
            <p className="text-sm text-text-muted leading-relaxed">
              {t("description")}
            </p>
          </div>

          {/* Product */}
          <div>
            <h4 className="text-sm font-semibold text-text-primary mb-4 uppercase tracking-wider">
              {t("product")}
            </h4>
            <ul className="space-y-3">
              <li>
                <Link
                  href="/pricing"
                  className="text-sm text-text-muted hover:text-text-primary transition-colors"
                >
                  {tc("pricing")}
                </Link>
              </li>
              <li>
                <Link
                  href="/dashboard"
                  className="text-sm text-text-muted hover:text-text-primary transition-colors"
                >
                  {tc("dashboard")}
                </Link>
              </li>
              <li>
                <Link
                  href="/jobs"
                  className="text-sm text-text-muted hover:text-text-primary transition-colors"
                >
                  {tc("jobs")}
                </Link>
              </li>
            </ul>
          </div>

          {/* Company */}
          <div>
            <h4 className="text-sm font-semibold text-text-primary mb-4 uppercase tracking-wider">
              {t("company")}
            </h4>
            <ul className="space-y-3">
              <li>
                <span className="text-sm text-text-muted hover:text-text-primary transition-colors cursor-pointer">
                  {t("about")}
                </span>
              </li>
              <li>
                <span className="text-sm text-text-muted hover:text-text-primary transition-colors cursor-pointer">
                  {t("blog")}
                </span>
              </li>
              <li>
                <span className="text-sm text-text-muted hover:text-text-primary transition-colors cursor-pointer">
                  {t("careers")}
                </span>
              </li>
              <li>
                <span className="text-sm text-text-muted hover:text-text-primary transition-colors cursor-pointer">
                  {t("contact")}
                </span>
              </li>
            </ul>
          </div>

          {/* Legal */}
          <div>
            <h4 className="text-sm font-semibold text-text-primary mb-4 uppercase tracking-wider">
              {t("legal")}
            </h4>
            <ul className="space-y-3">
              <li>
                <span className="text-sm text-text-muted hover:text-text-primary transition-colors cursor-pointer">
                  {t("privacy")}
                </span>
              </li>
              <li>
                <span className="text-sm text-text-muted hover:text-text-primary transition-colors cursor-pointer">
                  {t("terms")}
                </span>
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-12 pt-8 border-t border-border">
          <p className="text-sm text-text-muted text-center">
            &copy; {new Date().getFullYear()} CrediFlow. {t("rights")}
          </p>
        </div>
      </div>
    </footer>
  );
}

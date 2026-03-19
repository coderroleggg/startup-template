import { defineRouting } from "next-intl/routing";

export const routing = defineRouting({
  locales: ["en", "ru", "es", "pt"],
  defaultLocale: "en",
  localePrefix: "always",
});

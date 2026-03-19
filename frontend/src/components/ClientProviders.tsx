"use client";

import dynamic from "next/dynamic";

const GoogleTagManager = dynamic(
  () => import("@/components/GoogleTagManager"),
  { ssr: false }
);
const YandexMetrika = dynamic(() => import("@/components/YandexMetrika"), {
  ssr: false,
});
const CookieConsent = dynamic(() => import("@/components/CookieConsent"), {
  ssr: false,
});

export default function ClientProviders({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <>
      <GoogleTagManager />
      {children}
      <YandexMetrika />
      <CookieConsent />
    </>
  );
}

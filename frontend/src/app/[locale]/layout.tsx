import { NextIntlClientProvider } from "next-intl";
import { getMessages, setRequestLocale } from "next-intl/server";
import { hasLocale } from "next-intl";
import { notFound } from "next/navigation";
import { routing } from "@/i18n/routing";
import PlausibleProvider from "next-plausible";
import ClientProviders from "@/components/ClientProviders";
import Header from "@/components/Header";
import Footer from "@/components/Footer";

export function generateStaticParams() {
  return routing.locales.map((locale) => ({ locale }));
}

export default async function LocaleLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;

  if (!hasLocale(routing.locales, locale)) {
    notFound();
  }

  setRequestLocale(locale);
  const messages = await getMessages();

  const plausibleDomain =
    process.env.NEXT_PUBLIC_PLAUSIBLE_DOMAIN || "localhost";

  return (
    <html lang={locale} className="h-full antialiased">
      <body className="min-h-full flex flex-col bg-mesh">
        <PlausibleProvider
          domain={plausibleDomain}
          customDomain="https://analytics.coderr.online"
          trackOutboundLinks
          taggedEvents
        >
          <NextIntlClientProvider messages={messages}>
            <ClientProviders>
              <Header />
              <main className="flex-1 pt-16">{children}</main>
              <Footer />
            </ClientProviders>
          </NextIntlClientProvider>
        </PlausibleProvider>
      </body>
    </html>
  );
}

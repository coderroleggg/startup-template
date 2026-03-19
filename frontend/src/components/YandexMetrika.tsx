"use client";

import { useState, useEffect } from "react";
import Script from "next/script";
import { getConsentStatus, onConsentChange } from "./CookieConsent";

const YM_ID = process.env.NEXT_PUBLIC_YM_ID;

export default function YandexMetrika() {
  const [consented, setConsented] = useState(false);

  useEffect(() => {
    if (getConsentStatus() === "accepted") setConsented(true);
    const unsub = onConsentChange((s) => setConsented(s === "accepted"));
    return unsub;
  }, []);

  if (!consented || !YM_ID) return null;

  return (
    <>
      <Script
        id="yandex-metrika"
        strategy="afterInteractive"
        dangerouslySetInnerHTML={{
          __html: `
            (function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
            m[i].l=1*new Date();
            for (var j = 0; j < document.scripts.length; j++) {if (document.scripts[j].src === r) { return; }}
            k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})
            (window, document, "script", "https://mc.yandex.ru/metrika/tag.js", "ym");

            ym(${YM_ID}, "init", {
              clickmap: true,
              trackLinks: true,
              accurateTrackBounce: true
            });
          `,
        }}
      />
      <noscript>
        <div>
          <img
            src={`https://mc.yandex.ru/watch/${YM_ID}`}
            style={{ position: "absolute", left: "-9999px" }}
            alt=""
          />
        </div>
      </noscript>
    </>
  );
}

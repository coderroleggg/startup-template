"use client";

declare global {
  interface Window {
    ym?: (id: number, action: string, ...params: unknown[]) => void;
    dataLayer?: Record<string, unknown>[];
  }
}

type EventProps = Record<string, string | number | boolean>;

const YM_ID = parseInt(process.env.NEXT_PUBLIC_YM_ID || "0", 10);

class Analytics {
  private plausible:
    | ((eventName: string, options?: { props?: EventProps }) => void)
    | null = null;

  setPlausible(
    fn: (eventName: string, options?: { props?: EventProps }) => void
  ) {
    this.plausible = fn;
  }

  track(eventName: string, props?: EventProps) {
    try {
      // 1. Plausible
      if (this.plausible) {
        try {
          this.plausible(eventName, props ? { props } : undefined);
        } catch (e) {
          console.error("Plausible error:", e);
        }
      }

      // 2. Yandex.Metrika
      if (typeof window !== "undefined" && window.ym && YM_ID) {
        try {
          window.ym(YM_ID, "reachGoal", eventName, props);
        } catch (e) {
          console.error("Yandex error:", e);
        }
      }

      // 3. GTM / Google Analytics
      if (typeof window !== "undefined" && window.dataLayer) {
        try {
          window.dataLayer.push({ event: eventName, ...props });
        } catch (e) {
          console.error("GTM error:", e);
        }
      }
    } catch (e) {
      console.error("Analytics error:", e);
    }
  }

  // Typed convenience methods
  pageView(path: string) {
    this.track("pageview", { path });
  }
  paywallShown() {
    this.track("paywall_shown");
  }
  purchaseClick(plan: string) {
    this.track("purchase_click", { plan });
  }
  purchaseComplete(plan: string, amount: number) {
    this.track("purchase_complete", { plan, amount });
  }
  signupStarted() {
    this.track("signup_started");
  }
  signupCompleted(method: string) {
    this.track("signup_completed", { method });
  }
  loginCompleted(method: string) {
    this.track("login_completed", { method });
  }
  jobCreated(type: string) {
    this.track("job_created", { type });
  }
  jobCompleted(type: string) {
    this.track("job_completed", { type });
  }
}

export const analytics = new Analytics();

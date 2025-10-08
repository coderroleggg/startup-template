'use client';

declare global {
  interface Window {
    plausible?: (eventName: string, options?: { props?: Record<string, string | number | boolean> }) => void;
  }
}

type EventProps = Record<string, string | number | boolean>;

class Analytics {
  private plausible: ((eventName: string, options?: { props?: EventProps }) => void) | null = null;

  setPlausible(plausibleFn: (eventName: string, options?: { props?: EventProps }) => void) {
    this.plausible = plausibleFn;
  }

  track(eventName: string, props?: EventProps) {
    try {
      if (this.plausible) {
        try {
          this.plausible(eventName, props ? { props } : undefined);
        } catch (error) {
          console.error('Plausible tracking error:', error);
        }
      }
    } catch (error) {
      console.error('Analytics tracking error:', error);
    }
  }
}

export const analytics = new Analytics();
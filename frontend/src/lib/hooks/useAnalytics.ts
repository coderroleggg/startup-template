"use client";

import { useEffect } from "react";
import { usePlausible } from "next-plausible";
import { analytics } from "../analytics";

export function useAnalytics() {
  const plausible = usePlausible();

  useEffect(() => {
    analytics.setPlausible(plausible);
  }, [plausible]);

  return analytics;
}

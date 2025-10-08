'use client';

import { useEffect } from 'react';
import { usePlausible } from 'next-plausible';
import { analytics } from '../analytics';

export function useAnalytics() {
  const plausible = usePlausible();

  useEffect(() => {
    try {
      analytics.setPlausible(plausible);
    } catch (error) {
      console.error('Failed to set Plausible analytics:', error);
    }
  }, [plausible]);

  return analytics;
}
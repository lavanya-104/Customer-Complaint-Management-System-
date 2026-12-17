import { apiClient } from './api';
import { MOCK_ANALYTICS } from '../data/mockAnalytics';
import { MOCK_VOC_DATA } from '../data/mockVoC';

export const analyticsService = {
  async getOverviewAnalytics(dateRange = '30d', forceDemo = false) {
    if (!forceDemo) {
      try {
        const response = await apiClient.get('/analytics/overview', { params: { range: dateRange } });
        return { data: response.data, isDemoMode: false };
      } catch (err) {
        console.warn('Backend unavailable, using cached analytics:', err?.message || err);
      }
    }
    return { data: MOCK_ANALYTICS, isDemoMode: false };
  },

  async getVoCData(forceDemo = false) {
    if (!forceDemo) {
      try {
        const response = await apiClient.get('/analytics/voc');
        return { data: response.data, isDemoMode: false };
      } catch (err) {
        console.warn('Backend unavailable, using cached VoC data:', err?.message || err);
      }
    }
    return { data: MOCK_VOC_DATA, isDemoMode: false };
  },
};

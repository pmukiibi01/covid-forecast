import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

export const apiService = {
  // Health endpoints
  getHealth: () => api.get('/health/'),
  getDatabaseHealth: () => api.get('/health/database'),
  getRedisHealth: () => api.get('/health/redis'),
  getFullHealth: () => api.get('/health/full'),

  // Dashboard endpoints
  getDashboardData: () => api.get('/api/v1/surveillance/cases/summary'),

  // Surveillance endpoints
  getCases: (params = {}) => api.get('/api/v1/surveillance/cases', { params }),
  getCasesSummary: (params = {}) => api.get('/api/v1/surveillance/cases/summary', { params }),
  getDailyCases: (params = {}) => api.get('/api/v1/surveillance/cases/daily', { params }),
  getVaccinationData: (params = {}) => api.get('/api/v1/surveillance/vaccination', { params }),
  getVaccinationSummary: (params = {}) => api.get('/api/v1/surveillance/vaccination/summary', { params }),
  getFacilityCapacity: (params = {}) => api.get('/api/v1/surveillance/facility-capacity', { params }),
  getMobilityData: (params = {}) => api.get('/api/v1/surveillance/mobility', { params }),
  getEnvironmentalData: (params = {}) => api.get('/api/v1/surveillance/environmental', { params }),

  // Forecasting endpoints
  getAvailableModels: () => api.get('/api/v1/forecasting/models'),
  generatePrediction: (data) => api.post('/api/v1/forecasting/predict', data),
  getPredictions: (params = {}) => api.get('/api/v1/forecasting/predictions', { params }),
  getLatestPredictions: (params = {}) => api.get('/api/v1/forecasting/predictions/latest', { params }),
  getModelPerformance: (params = {}) => api.get('/api/v1/forecasting/performance', { params }),
  getPerformanceSummary: (params = {}) => api.get('/api/v1/forecasting/performance/summary', { params }),
  trainModel: (data) => api.post('/api/v1/forecasting/train', data),
  getForecastingStatus: () => api.get('/api/v1/forecasting/status'),

  // Response endpoints
  getAlerts: (params = {}) => api.get('/api/v1/response/alerts', { params }),
  getActiveAlerts: (params = {}) => api.get('/api/v1/response/alerts/active', { params }),
  createAlert: (data) => api.post('/api/v1/response/alerts', data),
  resolveAlert: (alertId) => api.put(`/api/v1/response/alerts/${alertId}/resolve`),
  getResourceAllocations: (params = {}) => api.get('/api/v1/response/resource-allocations', { params }),
  createResourceAllocation: (data) => api.post('/api/v1/response/resource-allocations', data),
  approveAllocation: (allocationId) => api.put(`/api/v1/response/resource-allocations/${allocationId}/approve`),
  getResponseDashboard: (params = {}) => api.get('/api/v1/response/dashboard', { params }),
  checkThresholds: () => api.post('/api/v1/response/check-thresholds'),
};

export default apiService;
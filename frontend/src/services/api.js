import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding JWT token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for handling 401 (Unauthorized)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // Auto logout on 401
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      // Optional: Redirect to login
      // window.location.href = '/login'; 
      // Better handled by AuthContext
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  login: async (email, password) => {
    const response = await api.post('/auth/login', { email, password });
    return response.data;
  },
  register: async (userData) => {
    const response = await api.post('/auth/register', userData);
    return response.data;
  },
  getCurrentUser: async () => {
    const response = await api.get('/auth/me');
    return response.data;
  },
};

export const doctorAPI = {
  getAll: async () => {
    const response = await api.get('/doctors');
    return response.data;
  },
  create: async (data) => {
    const response = await api.post('/doctors', data);
    return response.data;
  },
};

export const clinicAPI = {
  getAll: async () => {
    const response = await api.get('/clinics');
    return response.data;
  },
  create: async (data) => {
    const response = await api.post('/clinics', data);
    return response.data;
  },
};

export const scheduleAPI = {
  validate: async (data) => {
    const response = await api.post('/schedules/validate', data);
    return response.data;
  },
  create: async (data) => {
    const response = await api.post('/schedules', data);
    return response.data;
  },
  getByDoctor: async (doctorId) => {
    const response = await api.get(`/schedules/doctor/${doctorId}`);
    return response.data;
  },
};

export const appointmentAPI = {
  suggestClinic: async (data) => {
    const response = await api.post('/appointments/suggest-clinic', data);
    return response.data;
  },
  create: async (data) => {
    const response = await api.post('/appointments', data);
    return response.data;
  },
  getAll: async (params) => {
    const response = await api.get('/appointments', { params });
    return response.data;
  },
};

export default api;

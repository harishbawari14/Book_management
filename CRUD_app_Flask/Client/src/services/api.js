import axios from 'axios';

// Base API configuration
const API_BASE_URL = 'http://localhost:5000';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('book_app_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('book_app_token');
      localStorage.removeItem('book_app_user');
      
      // Redirect to login if not already there
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// Auth API calls
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getProfile: () => api.get('/auth/me'),
  testProtected: () => api.get('/auth/protected'),
};

// Books API calls (updated to use authenticated requests)
export const booksAPI = {
  getAll: () => api.get('/'),
  search: (keyword) => api.get('/search', { params: { keyword } }),
  create: (bookData) => api.post('/create', bookData),
  update: (id, bookData) => api.put(`/update/${id}`, bookData),
  delete: (id) => api.delete(`/delete/${id}`),
};

// System API calls
export const systemAPI = {
  healthCheck: () => api.get('/health'),
};

export default api;
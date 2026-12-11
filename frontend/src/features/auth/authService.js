import { apiRequest } from '../../services/api.js';

export const authService = {
  register: (values) => apiRequest('/auth/register', { method: 'POST', body: values }),
  login: (values) => apiRequest('/auth/login', { method: 'POST', body: values }),
  me: () => apiRequest('/auth/me'),
};

import { apiRequest } from '../../services/api.js';

function queryString(params) {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') query.set(key, value);
  });
  const value = query.toString();
  return value ? `?${value}` : '';
}

export const eventService = {
  list: (filters = {}) => apiRequest(`/events${queryString(filters)}`),
  get: (eventId) => apiRequest(`/events/${eventId}`),
  create: (values) => apiRequest('/events', { method: 'POST', body: values }),
  update: (eventId, values) => apiRequest(`/events/${eventId}`, { method: 'PATCH', body: values }),
  addSeats: (eventId, seats) => apiRequest(`/events/${eventId}/add-seats`, { method: 'POST', body: { seats } }),
  remove: (eventId) => apiRequest(`/events/${eventId}`, { method: 'DELETE' }),
};

import { apiRequest } from '../../services/api.js';

export const bookingService = {
  list: () => apiRequest('/bookings'),
  create: (eventId, quantity) => apiRequest('/bookings', {
    method: 'POST',
    body: { event_id: eventId, quantity },
  }),
  cancel: (bookingId) => apiRequest(`/bookings/${bookingId}/cancel`, { method: 'POST' }),
};

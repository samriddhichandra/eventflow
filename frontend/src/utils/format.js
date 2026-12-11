const currency = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
const date = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
const dateTime = new Intl.DateTimeFormat(undefined, {
  month: 'short', day: 'numeric', year: 'numeric', hour: 'numeric', minute: '2-digit',
});

export const formatPrice = (value) => currency.format(Number(value));
export const formatDate = (value) => date.format(new Date(value));
export const formatDateTime = (value) => dateTime.format(new Date(value));

export function toLocalDateTimeValue(value) {
  const local = new Date(value);
  const offset = local.getTimezoneOffset() * 60_000;
  return new Date(local.getTime() - offset).toISOString().slice(0, 16);
}

export function toApiDateTime(value) {
  return new Date(value).toISOString();
}

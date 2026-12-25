const response = await fetch('http://127.0.0.1:' + (process.env.SPEEDNET_PUBLIC_PORT || 80) + '/healthz', {
  signal: AbortSignal.timeout(3000)
});
if (!response.ok) process.exit(1);
const body = await response.json();
if (body.status !== 'ok' || body.database !== 'ok') process.exit(1);

import { writeFileSync } from 'node:fs';

const value = process.env.API_ORIGIN;
if (!value) throw new Error('Set API_ORIGIN to the HTTPS origin of the deployed FastAPI service.');
const api = new URL(value);
if (api.protocol !== 'https:' || ![api.origin, api.origin + '/'].includes(value)) {
  throw new Error('API_ORIGIN requires an HTTPS origin without credentials, path, query or fragment.');
}
writeFileSync('dist/_redirects', `/api/*  ${api.origin}/:splat  200!\n/admin  /index.html  200\n/admin/  /index.html  200\n`);

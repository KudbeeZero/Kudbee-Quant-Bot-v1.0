// The bot commits its numbers hourly with [skip ci], so a deploy never picks them
// up. This reads the latest copy from the public repo (5 minute edge cache) and
// falls back to the copy shipped with this deploy.
const LIVE = "https://raw.githubusercontent.com/KudbeeZero/Kudbee-Quant-Bot-v1.0/main/assets/data/track-record.json";

export async function onRequest({ request, env }) {
  let response;
  try {
    response = await fetch(LIVE, { cf: { cacheTtl: 300, cacheEverything: true } });
  } catch {
    response = null;
  }
  if (!response || !response.ok) {
    response = await env.ASSETS.fetch(new URL("/assets/data/track-record.json", request.url));
  }
  return new Response(response.body, {
    status: response.status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "public, max-age=300",
      "x-content-type-options": "nosniff",
    },
  });
}

/**
 * GautamTheAnalyst.io — Serverless Gemini / Vertex AI Express Portfolio Proxy
 * Deploy to Cloudflare Workers (or adapt for Vercel/Netlify Functions).
 * NEVER commit an API key into source control — store it via:
 *   wrangler secret put GEMINI_API_KEY
 */

const ALLOWED_ORIGINS = new Set([
  "https://reddygautam98.github.io",
  "http://localhost:8000",
  "http://127.0.0.1:8000"
]);

const ALLOWED_MODELS = new Set(["gemini-2.5-flash", "gemini-2.5-pro"]);

function corsHeaders(origin) {
  const allowOrigin = ALLOWED_ORIGINS.has(origin) ? origin : "https://reddygautam98.github.io";
  return {
    "Access-Control-Allow-Origin": allowOrigin,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin"
  };
}

function jsonResponse(body, status, origin) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": "application/json",
      ...corsHeaders(origin)
    }
  });
}

function resolveUpstreamUrl(apiKey, model) {
  const safeModel = encodeURIComponent(model);
  if (apiKey.startsWith("AQ.")) {
    return `https://aiplatform.googleapis.com/v1/publishers/google/models/${safeModel}:generateContent`;
  }
  return `https://generativelanguage.googleapis.com/v1beta/models/${safeModel}:generateContent`;
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(origin) });
    }
    if (request.method !== "POST") {
      return jsonResponse({ error: { message: "Method not allowed" } }, 405, origin);
    }

    const apiKey = (env.GEMINI_API_KEY || "").trim();
    if (!apiKey) {
      return jsonResponse({ error: { message: "Server missing GEMINI_API_KEY secret" } }, 500, origin);
    }

    let payload;
    try {
      payload = await request.json();
    } catch (_) {
      return jsonResponse({ error: { message: "Invalid JSON request body" } }, 400, origin);
    }

    const query = String(payload?.query || "").trim().slice(0, 400);
    if (!query) {
      return jsonResponse({ error: { message: "Missing query" } }, 400, origin);
    }

    const requestedModel = String(payload?.model || "gemini-2.5-flash").trim();
    const model = ALLOWED_MODELS.has(requestedModel) ? requestedModel : "gemini-2.5-flash";
    const contextItems = Array.isArray(payload?.context) ? payload.context.slice(0, 6) : [];
    const sysInstruction = String(payload?.systemInstruction || [
      "You are Gautam Reddy's interactive Portfolio & Project Discovery Assistant.",
      "Answer concisely in 2-4 factual sentences grounded strictly in MATCHED_PORTFOLIO_ITEMS.",
      "Disclose when artifacts are illustrative samples (PayTrack) or use simulated layers with Kaggle keys (DDPG)."
    ].join("\n"));

    const upstreamBody = {
      systemInstruction: { parts: [{ text: sysInstruction }] },
      contents: [
        {
          role: "user",
          parts: [
            {
              text: `Visitor Query: ${query}\n\nMATCHED_PORTFOLIO_ITEMS:\n${JSON.stringify(contextItems, null, 2)}`
            }
          ]
        }
      ],
      generationConfig: {
        temperature: 0.25,
        maxOutputTokens: 320
      }
    };

    try {
      const upstreamResp = await fetch(resolveUpstreamUrl(apiKey, model), {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "x-goog-api-key": apiKey
        },
        body: JSON.stringify(upstreamBody)
      });
      const data = await upstreamResp.json();
      if (!upstreamResp.ok) {
        const msg = data?.error?.message || `Upstream HTTP ${upstreamResp.status}`;
        return jsonResponse({ error: { message: msg } }, upstreamResp.status, origin);
      }

      const text = (data?.candidates?.[0]?.content?.parts || [])
        .map((p) => p?.text || "")
        .join("")
        .trim();

      if (!text) {
        return jsonResponse({ error: { message: "Empty model response" } }, 502, origin);
      }
      return jsonResponse({ text, model, mode: "proxy" }, 200, origin);
    } catch (err) {
      return jsonResponse({ error: { message: err?.message || "Upstream proxy failure" } }, 502, origin);
    }
  }
};

/**
 * GautamTheAnalyst.io — Serverless Gemini / Vertex AI Express Portfolio & Profile Proxy
 * Deploy to Cloudflare Workers (`proxy/wrangler.jsonc`).
 * NEVER commit an API key into source control — store it via:
 *   wrangler secret put GEMINI_API_KEY
 */

const ALLOWED_ORIGINS = new Set([
  "https://reddygautam98.github.io",
  "https://gautam-portfolio.gautam-the-analyst.workers.dev",
  "http://localhost:8000",
  "http://127.0.0.1:8000"
]);

const ALLOWED_MODELS = new Set([
  "gemini-3.5-flash-lite",
  "gemini-3.5-flash",
  "gemini-2.5-flash",
  "gemini-2.5-pro"
]);
const DEFAULT_MODEL = "gemini-3.5-flash-lite";
const MAX_REQUEST_BYTES = 49152;

function corsHeaders(origin) {
  const allowOrigin = ALLOWED_ORIGINS.has(origin) ? origin : "https://reddygautam98.github.io";
  return {
    "Access-Control-Allow-Origin": allowOrigin,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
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

function buildUpstreamEndpoints(apiKey, model) {
  const safeModel = encodeURIComponent(model);
  const endpoints = [
    {
      provider: "gemini-ai-studio",
      model,
      url: `https://generativelanguage.googleapis.com/v1beta/models/${safeModel}:generateContent`
    }
  ];
  if (model !== DEFAULT_MODEL) {
    endpoints.push({
      provider: "gemini-ai-studio",
      model: DEFAULT_MODEL,
      url: `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(DEFAULT_MODEL)}:generateContent`
    });
  }
  if (apiKey.startsWith("AQ.")) {
    endpoints.push({
      provider: "vertex-express",
      model,
      url: `https://aiplatform.googleapis.com/v1/publishers/google/models/${safeModel}:generateContent`
    });
  }
  return endpoints;
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    const reqUrl = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(origin) });
    }

    const apiKey = (env.GEMINI_API_KEY || "").trim();

    if (request.method === "GET" && (reqUrl.pathname === "/" || reqUrl.pathname === "/health")) {
      return jsonResponse({
        ok: true,
        service: "gautam-portfolio-agent-proxy",
        configured: Boolean(apiKey),
        defaultModel: DEFAULT_MODEL
      }, 200, origin);
    }

    if (request.method !== "POST") {
      return jsonResponse({ error: { message: "Method not allowed" } }, 405, origin);
    }

    if (!apiKey) {
      console.error(JSON.stringify({ message: "missing GEMINI_API_KEY binding", path: reqUrl.pathname }));
      return jsonResponse({ error: { message: "Server missing GEMINI_API_KEY secret" } }, 500, origin);
    }

    const contentLength = Number(request.headers.get("Content-Length") || 0);
    if (contentLength > MAX_REQUEST_BYTES) {
      return jsonResponse({ error: { message: "Payload too large" } }, 413, origin);
    }

    let rawBody;
    try {
      rawBody = await request.text();
    } catch (_) {
      return jsonResponse({ error: { message: "Unable to read request body" } }, 400, origin);
    }

    if (rawBody.length > MAX_REQUEST_BYTES) {
      return jsonResponse({ error: { message: "Payload too large" } }, 413, origin);
    }

    let payload;
    try {
      payload = JSON.parse(rawBody);
    } catch (_) {
      return jsonResponse({ error: { message: "Invalid JSON request body" } }, 400, origin);
    }

    const query = String(payload?.query || "").trim().slice(0, 500);
    if (!query) {
      return jsonResponse({ error: { message: "Missing query" } }, 400, origin);
    }

    const requestedModel = String(payload?.model || DEFAULT_MODEL).trim();
    const model = ALLOWED_MODELS.has(requestedModel) ? requestedModel : DEFAULT_MODEL;
    const contextItems = Array.isArray(payload?.context) ? payload.context.slice(0, 6) : [];
    const profileCtx = payload?.profile && typeof payload.profile === "object" ? payload.profile : null;
    const historyItems = Array.isArray(payload?.history) ? payload.history.slice(-4) : [];

    const sysInstruction = String(payload?.systemInstruction || [
      "You are Gautam Reddy's executive Profile & Portfolio Assistant.",
      "Answer concisely in 2 to 4 plain, helpful sentences tailored to a recruiter, hiring manager, or engineering stakeholder.",
      "Strictly use only facts present in CANDIDATE_PROFILE, CONVERSATION_HISTORY, and MATCHED_PORTFOLIO_ITEMS.",
      "Respect site boundaries: Gautam's title is Business Analyst; no downloadable resume file exists (use resume.html view/print); phone number and salary/CTC are not listed publicly; PayTrack BA samples are fictional and DDPG pairs Kaggle order keys with simulated layers."
    ].join("\n")).slice(0, 2600);

    const promptSections = [
      `Visitor Query: ${query}`
    ];
    if (profileCtx) {
      promptSections.push(`CANDIDATE_PROFILE:\n${JSON.stringify(profileCtx)}`);
    }
    if (historyItems.length) {
      promptSections.push(`RECENT_CONVERSATION:\n${JSON.stringify(historyItems)}`);
    }
    promptSections.push(`MATCHED_PORTFOLIO_ITEMS:\n${JSON.stringify(contextItems, null, 2)}`);

    const upstreamBody = {
      systemInstruction: { parts: [{ text: sysInstruction }] },
      contents: [
        {
          role: "user",
          parts: [{ text: promptSections.join("\n\n") }]
        }
      ],
      generationConfig: {
        temperature: 0.25,
        maxOutputTokens: 360
      }
    };

    try {
      const endpoints = buildUpstreamEndpoints(apiKey, model);
      let upstreamResp = null;
      let data = null;
      let usedProvider = endpoints[0].provider;
      let usedModel = model;
      const attemptErrors = [];

      for (let i = 0; i < endpoints.length; i++) {
        const target = endpoints[i];
        usedProvider = target.provider;
        usedModel = target.model;
        console.log(JSON.stringify({
          message: "portfolio agent proxy request",
          model: usedModel,
          contextCount: contextItems.length,
          hasProfile: Boolean(profileCtx),
          historyTurns: historyItems.length,
          provider: usedProvider,
          attempt: i + 1
        }));

        upstreamResp = await fetch(target.url, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "x-goog-api-key": apiKey
          },
          body: JSON.stringify(upstreamBody),
          signal: AbortSignal.timeout(11000)
        });
        data = await upstreamResp.json();
        if (upstreamResp.ok) break;
        const stepMsg = data?.error?.message || `Upstream HTTP ${upstreamResp.status}`;
        attemptErrors.push(`${usedProvider} (${upstreamResp.status}): ${stepMsg}`);
        if (![400, 401, 403, 404, 429, 503].includes(upstreamResp.status)) break;
      }

      if (!upstreamResp || !upstreamResp.ok) {
        const msg = attemptErrors.length > 1
          ? attemptErrors.join(" | ")
          : (attemptErrors[0] || data?.error?.message || `Upstream HTTP ${upstreamResp?.status || 502}`);
        console.error(JSON.stringify({ message: "upstream api error", status: upstreamResp?.status, provider: usedProvider, error: msg }));
        return jsonResponse({ error: { message: msg } }, upstreamResp?.status || 502, origin);
      }

      const text = (data?.candidates?.[0]?.content?.parts || [])
        .map((p) => p?.text || "")
        .join("")
        .trim();

      if (!text) {
        console.error(JSON.stringify({ message: "empty upstream candidates", model: usedModel, provider: usedProvider }));
        return jsonResponse({ error: { message: "Empty model response" } }, 502, origin);
      }

      return jsonResponse({ text, model: usedModel, mode: "proxy", provider: usedProvider }, 200, origin);
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Upstream proxy failure";
      console.error(JSON.stringify({ message: "proxy fetch exception", error: msg }));
      return jsonResponse({ error: { message: msg } }, 502, origin);
    }
  }
};

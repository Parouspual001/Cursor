const http = require("http");
const https = require("https");
const { URL } = require("url");

const PORT = Number.parseInt(process.env.PORT, 10) || 3000;
const DONATION_HOST = "donate.palestinecampaign.org";

const UPSTREAM_HEADERS = {
  accept:
    "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
  "accept-language": "en-US,en;q=0.9",
  "cache-control": "max-age=0",
  referer: "https://www.google.com/",
  "sec-ch-ua": '"Not_A Brand";v="99", "Google Chrome";v="109", "Chromium";v="109"',
  "sec-ch-ua-mobile": "?0",
  "sec-ch-ua-platform": '"Windows"',
  "sec-fetch-dest": "document",
  "sec-fetch-mode": "navigate",
  "sec-fetch-site": "cross-site",
  "sec-fetch-user": "?1",
  "upgrade-insecure-requests": "1",
  "user-agent":
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
  "accept-encoding": "identity"
};

const server = http.createServer((req, res) => {
  if (req.method !== "GET") {
    res.writeHead(405, { "content-type": "application/json" });
    res.end(JSON.stringify({ error: "Only GET is supported." }));
    return;
  }

  const requestUrl = new URL(req.url, `http://${req.headers.host}`);
  const isDonationRoute =
    requestUrl.pathname === "/" || requestUrl.pathname === "/donation";

  if (!isDonationRoute) {
    res.writeHead(404, { "content-type": "application/json" });
    res.end(JSON.stringify({ error: "Not found." }));
    return;
  }

  const cc = requestUrl.searchParams.get("cc");
  if (!cc) {
    res.writeHead(400, { "content-type": "application/json" });
    res.end(
      JSON.stringify({
        error: "Missing required query parameter: cc"
      })
    );
    return;
  }

  if (cc.length > 10) {
    res.writeHead(400, { "content-type": "application/json" });
    res.end(JSON.stringify({ error: "cc value is too long." }));
    return;
  }

  const upstreamPath = `/?cc=${encodeURIComponent(cc)}`;
  const upstreamRequest = https.request(
    {
      hostname: DONATION_HOST,
      method: "GET",
      path: upstreamPath,
      headers: {
        ...UPSTREAM_HEADERS,
        host: DONATION_HOST
      }
    },
    (upstreamResponse) => {
      const headers = {
        "content-type":
          upstreamResponse.headers["content-type"] || "text/html"
      };

      if (upstreamResponse.headers["cache-control"]) {
        headers["cache-control"] = upstreamResponse.headers["cache-control"];
      }

      res.writeHead(upstreamResponse.statusCode || 502, headers);
      upstreamResponse.pipe(res);
    }
  );

  upstreamRequest.on("error", (error) => {
    res.writeHead(502, { "content-type": "application/json" });
    res.end(
      JSON.stringify({
        error: "Upstream request failed.",
        detail: error.message
      })
    );
  });

  upstreamRequest.end();
});

server.listen(PORT, () => {
  console.log(`Donation API listening on port ${PORT}`);
});

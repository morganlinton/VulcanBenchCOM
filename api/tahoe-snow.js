"use strict";

// The latest airport observations on both sides of the lake, in one NOAA request.
const endpoint = "https://aviationweather.gov/api/data/metar?ids=KTVL,KTRK&format=json";
const stations = new Set(["KTVL", "KTRK"]);
const lifetime = 90 * 60 * 1000;

function intensity(weather = "") {
  let level = 0;
  for (const group of weather.split(/\s+/)) {
    // METAR precipitation groups can combine rain and snow. Exclude snow
    // blowing off the ground (BLSN, DRSN) and reports in the vicinity (VC).
    const match = /^([+-]?)(?:SH|TS|FZ)?((?:DZ|RA|SN|SG|PL|GR|GS|UP)+)$/.exec(group);
    if (!match || !match[2].includes("SN")) continue;
    level = Math.max(level, match[1] === "+" ? 3 : match[1] === "-" ? 1 : 2);
  }
  return level;
}

function selectReport(reports, now) {
  const latest = new Map();
  for (const report of reports) {
    if (!stations.has(report?.icaoId) || !Number.isFinite(report.obsTime)) continue;
    const observed = report.obsTime * 1000;
    if (observed > now + 60000 || observed + lifetime <= now) continue;
    if (latest.get(report.icaoId)?.observed >= observed) continue;
    // A reported zero means calm. Keep missing wind distinct from calm.
    const windKnots = Number.isInteger(report.wspd) && report.wspd >= 0 ? report.wspd : null;
    const gustKnots = windKnots !== null && Number.isInteger(report.wgst) && report.wgst > windKnots
      ? report.wgst : null;
    // METAR reports the source bearing clockwise from true north.
    const windFromDegrees = windKnots > 0 && Number.isInteger(report.wdir)
      && report.wdir >= 0 && report.wdir <= 360 ? report.wdir : null;
    latest.set(report.icaoId, {
      station: report.icaoId, observed, expires: observed + lifetime,
      level: intensity(report.wxString ?? ""), windKnots, gustKnots,
      windFromDegrees, variableWind: windKnots > 0 && report.wdir === "VRB",
    });
  }
  return [...latest.values()].sort((a, b) => b.level - a.level || b.observed - a.observed)[0];
}

module.exports = async function tahoeSnow(req, res) {
  if (req.method !== "GET") {
    res.setHeader("Allow", "GET");
    res.statusCode = 405;
    return res.end();
  }
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  let report;
  try {
    const response = await fetch(endpoint, {
      headers: {"User-Agent": "VulcanBench/1.0 (https://vulcanbench.com)"},
      signal: AbortSignal.timeout(12000),
    });
    if (response.ok && response.status !== 204) {
      report = selectReport(await response.json(), Date.now());
    }
  } catch {
    // An unavailable observation is different from a report of no snow.
  }
  res.setHeader("Cache-Control", report
    ? "public, max-age=60, s-maxage=300, stale-while-revalidate=60"
    : "public, max-age=30, s-maxage=60");
  res.end(JSON.stringify(report ?? null));
};

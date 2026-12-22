"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const handler = require("../api/tahoe-snow");

function metar(wxString, age = 5, icaoId = "KTVL") {
  return {icaoId, wxString, obsTime: Math.floor(Date.now()/1000) - age*60};
}

async function request(t, reports, method = "GET") {
  const headers = {};
  let body;
  const res = {
    setHeader(key, value) { headers[key] = value; },
    end(value) { body = value; },
  };
  const upstream = t.mock.method(global, "fetch", async () => {
    if (reports instanceof Error) throw reports;
    return Response.json(reports);
  });
  try {
    await handler({method}, res);
    assert.equal(upstream.mock.callCount(), method === "GET" ? 1 : 0);
    if (method !== "GET") return res.statusCode;
    assert.match(headers["Cache-Control"], /s-maxage=/);
    return JSON.parse(body);
  } finally {
    upstream.mock.restore();
  }
}

test("classifies falling snow, including showers and mixed precipitation", async t => {
  for (const [code, level] of [[undefined, 0], ["RA BR", 0], ["BLSN DRSN VCSH", 0],
    ["-SN", 1], ["-RASN BR", 1], ["SHSN", 2], ["SN BLSN", 2], ["+SN FZFG", 3], ["+TSSN", 3]]) {
    assert.equal((await request(t, [metar(code)])).level, level, code);
  }
});

test("uses the strongest current report, excluding superseded and stale observations", async t => {
  const truckee = metar("SN", 18, "KTRK");
  const report = await request(t, [metar("-SN"), metar("+SN", 25), truckee, metar("+SN", 4, "OTHER")]);
  assert.equal(report.station, "KTRK");
  assert.equal(report.level, 2);
  assert.equal(report.observed, truckee.obsTime*1000);
  assert.equal(report.expires - report.observed, 90*60000);
  assert.equal((await request(t, [metar("+SN", 95), metar("RA", 20, "KTRK")])).level, 0);
});

test("wind and gusts belong to the same observation as the snow", async t => {
  const snow = {...metar("SN", 12, "KTRK"), wspd: 14, wgst: 28, wdir: 270};
  const clear = {...metar(undefined), wspd: 3, wdir: 90};
  const report = await request(t, [clear, snow, {...metar("+SN", 32, "KTRK"), wspd: 30}]);
  assert.equal(report.station, "KTRK");
  assert.equal(report.windKnots, 14);
  assert.equal(report.gustKnots, 28);
  assert.equal(report.windFromDegrees, 270);
  const dry = await request(t, [clear]);
  assert.equal(dry.windKnots, 3);
  assert.equal(dry.gustKnots, null);
  assert.equal(dry.windFromDegrees, 90);
});

test("only moving air with a valid bearing has a wind direction", async t => {
  for (const [wspd, wdir, expected] of [
    [3, 360, 360], [4, 0, 0], [0, 0, null], [0, 180, null], [undefined, 40, null],
    [3, "VRB", null], [6, null, null], [5, 361, null], [5, -10, null], [5, "90", null],
  ]) {
    const report = await request(t, [{...metar(), wspd, wdir}]);
    assert.equal(report.windFromDegrees, expected);
    assert.equal(report.variableWind, wdir === "VRB");
  }
});

test("calm is zero, missing wind is unknown and gusts must exceed sustained wind", async t => {
  for (const [wspd, wgst, expected] of [
    [0, undefined, 0], [7, 5, 7], [7, "20", 7], [-1, 20, null],
    [undefined, 14, null], [null, null, null], ["VRB", 20, null],
  ]) {
    const report = await request(t, [{...metar("-SN"), wspd, wgst}]);
    assert.equal(report.windKnots, expected);
    assert.equal(report.gustKnots, null);
    assert.equal(report.level, 1);
  }
});

test("unavailable data cannot start a storm", async t => {
  for (const input of [[], [metar("+SN", 91)], [metar("+SN", -5)], null, new Error("offline")]) {
    assert.equal(await request(t, input), null);
  }
  assert.equal(await request(t, [], "POST"), 405);
});

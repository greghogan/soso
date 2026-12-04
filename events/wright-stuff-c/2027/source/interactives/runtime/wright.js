(function (root) {
  "use strict";

  const logMultiplier = { complete: 1.2, partial: 1.1, none: 1 };

  function flightScore(flights, log, competitionViolation) {
    const official = flights.filter(flight => flight.seconds !== null);
    if (!official.length) return { status: "no-flight" };
    const tier = competitionViolation || official.some(flight => !flight.construction) ? 2 : 1;
    const multiply = logMultiplier[log];
    const scores = official.map(flight => flight.seconds * multiply).sort((left, right) => right - left);
    return { status: "scored", tier, multiplier: multiply, best: scores[0], second: scores[1] ?? 0 };
  }

  function median(readings) {
    return [...readings].sort((left, right) => left - right)[1];
  }

  function flightSetup(settings) {
    const turns = settings.ratio * (settings.wind - settings.backoff);
    const areaDm = settings.areaCm / 100;
    const loading = (settings.airframe + settings.motor) / areaDm;
    return { turns, loading };
  }

  const api = { flightScore, median, flightSetup };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.WrightStuff = api;
})(globalThis);

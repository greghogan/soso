'use strict';

const logMultipliers = {complete: 1.2, partial: 1.1, absent: 1};

function scoreFlights(flights, log) {
  const scored = flights.map(flight => ({...flight, points: flight.time * logMultipliers[log]}));
  const descending = (a, b) => b.points - a.points || a.number - b.number;
  const legal = scored.filter(flight => !flight.penalty).sort(descending);
  const penalized = scored.filter(flight => flight.penalty).sort(descending);
  const counted = [...legal, ...penalized].slice(0, 3);
  const unused = scored.filter(flight => !counted.includes(flight)).sort(descending);
  return {
    counted,
    unused,
    hasPenalties: penalized.length > 0,
    tier: counted.some(flight => flight.penalty) ? 2 : 1,
    total: counted.reduce((sum, flight) => sum + flight.points, 0),
  };
}

function medianTime(values) {
  const sorted = [...values].sort((a, b) => a - b);
  return sorted[1];
}

function glideEstimate(startHeight, endHeight, interval) {
  const sink = (startHeight - endHeight) / interval;
  return {sink, remaining: endHeight / sink, steady: startHeight / sink};
}

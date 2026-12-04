"use strict";

const logFactors = Object.freeze({complete: 100, incomplete: 85, missing: 70});
const illustration = Object.freeze({gravity: 9.81, airDensity: 1.2});

function recordedHundredths(seconds) {
    const ticks = Math.round(seconds * 100);
    if (!Number.isFinite(seconds) || seconds < 0 || !Number.isSafeInteger(ticks * 1e6) ||
        Math.abs(seconds * 100 - ticks) > 1e-7) {
        throw new RangeError("Use nonnegative timer readings with at most two decimal places.");
    }
    return ticks;
}

function scoreFlight(flight, log) {
    if (!Object.hasOwn(logFactors, log)) throw new RangeError("Choose the practice log status.");
    if (flight === null) return null;
    const {times, separated, ceiling} = flight;
    if (times.length !== 3) throw new RangeError("Enter all three timer readings for each recorded flight.");
    const ordered = times.map(recordedHundredths).sort((a, b) => a - b);
    const separationFactor = separated ? 100 : 90;
    const ceilingFactor = ceiling ? 25 : 100;
    const raw = ordered[1] / 100;
    const factor = logFactors[log] * separationFactor * ceilingFactor;
    return {raw, multiplier: factor / 1e6, score: ordered[1] * factor / 1e8};
}

function scoreEntry(log, flights) {
    if (flights.length !== 2) throw new RangeError("Use the two flight slots.");
    const recorded = flights.map(flight => scoreFlight(flight, log));
    if (recorded.every(flight => flight === null)) {
        return {flights: recorded, best: null, other: null};
    }
    const [first, second] = recorded.map(flight => flight?.score ?? 0);
    return {flights: recorded, best: Math.max(first, second), other: Math.min(first, second)};
}

function descent({widthCm, ventCm, massGrams, drag, openingHeight}) {
    if (![widthCm, ventCm, massGrams, drag, openingHeight].every(Number.isFinite) ||
        widthCm <= 0 || ventCm < 0 || ventCm >= widthCm || massGrams <= 0 ||
        drag <= 0 || openingHeight <= 0) {
        throw new RangeError("Use positive size, mass, drag coefficient and opening height. The vent must fit within the canopy.");
    }
    const area = 2 * Math.tan(Math.PI / 8) * (widthCm / 100) ** 2 - Math.PI * (ventCm / 200) ** 2;
    const speed = Math.sqrt((2 * massGrams / 1000 * illustration.gravity) /
        (illustration.airDensity * drag * area));
    const seconds = openingHeight / speed;
    if (![area, speed, seconds].every(value => value > 0 && Number.isFinite(value))) {
        throw new RangeError("Use measurements at the scale of a ping-pong payload.");
    }
    return {area, speed, seconds};
}

function compareOpening(inputs) {
    const candidate = descent(inputs);
    const reference = descent({widthCm: 30, ventCm: 3, massGrams: 5, drag: inputs.drag, openingHeight: 3.5});
    const equalHeight = candidate.speed * reference.seconds;
    return {candidate, reference, equalHeight, margin: inputs.openingHeight - equalHeight};
}

function bindExplorer(doc) {
    const byId = id => doc.getElementById(id);
    const number = (value, min = 0, max = 8) => value.toLocaleString("en-US",
        {minimumFractionDigits: min, maximumFractionDigits: max});
    const scoreForm = byId("score-form");
    const scoreOutput = byId("score-output");
    const descentForm = byId("descent-form");
    const descentOutput = byId("descent-output");

    function flightAt(index) {
        const fields = Array.from(doc.querySelectorAll("[data-flight='" + index + "'] .timer"));
        if (fields.every(field => field.value === "")) return null;
        return {times: fields.map(field => field.valueAsNumber),
            separated: byId("separated-" + index).checked, ceiling: byId("ceiling-" + index).checked};
    }
    scoreForm.addEventListener("submit", event => {
        event.preventDefault();
        try {
            const scores = scoreEntry(byId("log").value, [flightAt(1), flightAt(2)]);
            const rows = scores.flights.map((flight, index) =>
                "Flight " + (index + 1) + " · " + (flight === null ? "No scored attempt" :
                    number(flight.raw, 2, 2) + " s × " + number(flight.multiplier) + " = " + number(flight.score)));
            if (scores.best === null) rows.push("Participation only if no launch can be made.");
            else rows.push("Score " + number(scores.best) + " · Other-flight tiebreak " + number(scores.other));
            scoreOutput.textContent = rows.join("\n");
        } catch (error) {
            scoreOutput.textContent = error.message;
        }
    });
    scoreForm.addEventListener("input", () => { scoreOutput.textContent = ""; });
    descentForm.addEventListener("submit", event => {
        event.preventDefault();
        try {
            const inputs = Object.fromEntries(["widthCm", "ventCm", "massGrams", "drag", "openingHeight"]
                .map(id => [id, byId(id).valueAsNumber]));
            const {candidate: result, reference, equalHeight, margin} = compareOpening(inputs);
            descentOutput.textContent = "Nominal area " + number(result.area, 4, 4) + " m² · " +
                "Terminal speed about " + number(result.speed, 2, 2) + " m/s · " +
                "Steady descent estimate " + number(result.seconds, 2, 2) + " s.\n" +
                "To match the 30 cm example’s " + number(reference.seconds, 2, 2) +
                " s, your canopy needs " + number(equalHeight, 2, 2) + " m of fully open descent. " +
                (Math.abs(margin) < 0.005 ? "Your setting matches within 0.005 m." :
                    "Your setting is " + number(Math.abs(margin), 2, 2) + " m " +
                    (margin > 0 ? "above" : "below") + " that height.");
        } catch (error) {
            descentOutput.textContent = error.message;
        }
    });
    descentForm.addEventListener("input", () => { descentOutput.textContent = ""; });
    scoreForm.hidden = false;
    descentForm.hidden = false;
}

if (typeof module !== "undefined") module.exports = {scoreFlight, scoreEntry, descent, compareOpening};
if (typeof document !== "undefined") bindExplorer(document);

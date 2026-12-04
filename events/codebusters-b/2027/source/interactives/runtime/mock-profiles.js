/* Draft schedules for the separate full-mock workflow, not v1 quick practice. */
"use strict";
const CodebustersMockProfiles = (() => {
  const common = new Set([
    "aristocrat-timed","aristocrat","patristocrat","xenocrypt","atbash","caesar",
    "baconian","checkerboard-keys","complete-columnar","cryptarithm",
    "fractionated-morse","nihilist-keys","porta-key","homophonic"
  ]);
  const advanced = new Set(["checkerboard-crib","nihilist-crib","porta-crib","homophonic-key-letters"]);
  const noBonus = new Set(["aristocrat-timed","aristocrat","patristocrat","xenocrypt"]);
  const bonusHomophonic = new Set(["homophonic","homophonic-key-letters"]);
  const make = (rules, ids) => Object.freeze({
    rules, minutes:50,
    slots:Object.freeze(ids.split(/\s+/).map(id => Object.freeze({
      family:id.replace(/\*$/,""), special:id.endsWith("*")
    })))
  });
  const regional = make("regional", [
    "aristocrat-timed atbash caesar aristocrat baconian* checkerboard-keys porta-key nihilist-keys",
    "aristocrat cryptarithm complete-columnar patristocrat baconian xenocrypt checkerboard-keys",
    "fractionated-morse* porta-key aristocrat nihilist-keys cryptarithm baconian complete-columnar",
    "aristocrat fractionated-morse homophonic*"
  ].join(" "));
  const state = make("state-national", [
    "aristocrat-timed atbash caesar aristocrat baconian checkerboard-keys porta-key nihilist-keys",
    "patristocrat cryptarithm complete-columnar xenocrypt fractionated-morse aristocrat baconian",
    "atbash checkerboard-crib* porta-crib aristocrat nihilist-crib* cryptarithm patristocrat",
    "caesar fractionated-morse complete-columnar xenocrypt baconian aristocrat homophonic* homophonic-key-letters"
  ].join(" "));
  const profiles = Object.freeze({regional,state});

  // Validates the slot design only, not rules compliance of individual questions.
  function validateSchedule(profile) {
    const {rules,slots} = profile;
    if (!["regional","state-national"].includes(rules)) throw new Error("Unknown rules profile.");
    const higher = rules === "state-national";
    if (slots.length !== (higher ? 30 : 25)) throw new Error("Wrong length for the SOSO preset.");
    if (slots[0].family !== "aristocrat-timed" ||
      slots.filter(s=>s.family==="aristocrat-timed").length!==1)
      throw new Error("Use exactly one timed Aristocrat, at question 1.");
    if (slots.some(s=>!common.has(s.family) && !(higher && advanced.has(s.family))))
      throw new Error("Question variant is not eligible for this tier.");
    const spanish = slots.filter(s=>s.family==="xenocrypt").length;
    if (higher ? spanish < 1 || spanish > 2 : spanish > 1)
      throw new Error("Wrong number of Spanish Xenocrypts.");
    const specials = slots.filter(s=>s.special);
    if (specials.length>3 || specials.some(s=>noBonus.has(s.family)) ||
      !specials.some(s=>bonusHomophonic.has(s.family)))
      throw new Error("Use up to three eligible specials, including a Homophonic.");
    return true;
  }

  const availableTables = Object.freeze([
    ["English letter frequencies", ["aristocrat-timed","aristocrat","patristocrat"]],
    ["Spanish letter frequencies", ["xenocrypt"]],
    ["Morse code", ["fractionated-morse"]],
    ["Porta", ["porta-key","porta-crib"]],
    ["Atbash", ["atbash"]],
    ["Baconian", ["baconian"]]
  ].map(([name, families])=>Object.freeze({name,families:Object.freeze(families)})));

  function resourceTables(profile) {
    const used = new Set(profile.slots.map(s=>s.family));
    return availableTables.filter(table=>table.families.some(family=>used.has(family)))
      .map(table=>table.name);
  }
  return {profiles,validateSchedule,resourceTables};
})();
if (typeof module !== "undefined") module.exports = CodebustersMockProfiles;

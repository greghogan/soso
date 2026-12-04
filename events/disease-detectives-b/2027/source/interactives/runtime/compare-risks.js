'use strict';

const form = document.querySelector('#composition');
const policyHeat = form.elements.namedItem('policy');
const comparisonHeat = form.elements.namedItem('comparison');
const standardHeat = form.elements.namedItem('standard');
const policy = { hot: 15, cool: 2.5 };
const comparison = { hot: 25, cool: 5 };

function risk(rates, hotPercent) {
    const hotFraction = hotPercent / 100;
    return hotFraction * rates.hot + (1 - hotFraction) * rates.cool;
}

function display(id, content) {
    document.getElementById(id).textContent = content;
}

function describe(policyRisk, comparisonRisk) {
    const difference = policyRisk - comparisonRisk;
    if (Math.abs(difference) < 1e-9) {
        return 'equal to';
    }
    return difference > 0 ? 'higher than' : 'lower than';
}

function render() {
    const policyMix = policyHeat.valueAsNumber;
    const comparisonMix = comparisonHeat.valueAsNumber;
    const standardMix = standardHeat.valueAsNumber;
    const crudePolicy = risk(policy, policyMix);
    const crudeComparison = risk(comparison, comparisonMix);
    const standardizedPolicy = risk(policy, standardMix);
    const standardizedComparison = risk(comparison, standardMix);

    const crudeRatio = (crudePolicy / crudeComparison).toFixed(2);
    const standardRatio = (standardizedPolicy / standardizedComparison).toFixed(2);

    display('policy-value', policyMix + '%');
    display('comparison-value', comparisonMix + '%');
    display('standard-value', standardMix + '%');
    display('crude-policy', crudePolicy.toFixed(2) + '%');
    display('crude-comparison', crudeComparison.toFixed(2) + '%');
    display('crude-ratio', crudeRatio);
    display('mobile-crude', crudeRatio);
    display('standard-policy', standardizedPolicy.toFixed(2) + '%');
    display('standard-comparison', standardizedComparison.toFixed(2) + '%');
    display('standard-ratio', standardRatio);
    display('mobile-standard', standardRatio);
    display('interpretation', 'Policy risk is ' + describe(crudePolicy, crudeComparison) + ' comparison risk with each group’s own mix, and ' + describe(standardizedPolicy, standardizedComparison) + ' comparison risk with the common mix.');
    display('arithmetic', 'Policy crude calculation: ' + policyMix + '% × 15% + ' + (100 - policyMix) + '% × 2.5% = ' + crudePolicy.toFixed(2) + '%.');
}

form.addEventListener('input', render);
form.addEventListener('reset', () => requestAnimationFrame(render));
render();

# Atlanta comparison observations

Compare two USGS Atlanta gages on one pair of axes. The derived metric is
instantaneous discharge divided by the drainage area reported in the USGS
site inventory. Colors, line patterns and crest marks distinguish the traces.

- [Peachtree Creek at Atlanta, 02336300](https://waterdata.usgs.gov/monitoring-location/USGS-02336300/),
  86.8 square miles. Reuse the selected observations from the Division B
  [Peachtree series](../../../../dynamic-planet-b/2027/source/observations/peachtree-discharge.csv).
- [Proctor Creek at Jackson Parkway, 02336526](https://waterdata.usgs.gov/monitoring-location/USGS-02336526/),
  13.4 square miles. `proctor-discharge.csv` uses the instantaneous USGS
  parameter 00060, retaining local timestamps, discharge in ft³/s and
  the approved qualifier A. The query requested September 26–29, 2024.
  We extract September 26 at 18:00 through September 27 at 06:45 EDT, an
  uninterrupted approved 15-minute window at both gages. The next
  Peachtree interval contains an estimated value and the later series
  are sampled less frequently.
- Run `python3 source/observations/generate_comparison.py` from the event
  directory to regenerate `source/figures/atlanta-unit-discharge.svg`
  from both CSVs. There are 52 readings per station in the plotted window.

The single-gage figure reused in the core lesson shows the four-day
Peachtree record in raw units and includes points on the later recession.
The new two-gage figure narrows the interval and changes the plotted
quantity to let students compare timing and area-normalized peaks. Neither
figure supplies rainfall timing or amounts for the two catchments.

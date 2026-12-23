# Electric vehicles and hydrocarbon electricity

Alyssa Solen — SI Foundations

This note does the arithmetic behind a thread on X from 14 December 2026. Elon Musk wrote that electric vehicles still have a large efficiency advantage when every kilowatt-hour comes from burning fuel, because a stationary power plant is a better heat engine than a car. Jesse Peltan had put the same idea as “1 joule of electricity replaces ~8 joules of gas,” and had said a fleet of Cybercabs could be charged from diesel generators and still cut oil use sharply. Musk’s follow-up was the thermodynamic reason: a car cannot carry a second turbine that runs on its own exhaust, so it cannot approach the Carnot limit the way a combined-cycle plant can.

Two questions get separate answers below.

1. **Same energy at the wheels.** For one megajoule delivered to the tires, how much primary fuel does each path consume?
2. **Cars actually sold.** Using model-year 2024 fuel economy, how much primary fuel does one mile require?

The first question is the one the thread is about. The second is what oil demand depends on. They are not the same number, because a 2024 electric vehicle and a 2024 gasoline car are not the same vehicle, and because real gasoline cars do not sit at one tank-to-wheel efficiency.

`calculate_efficiency.py` is the calculator. Every figure in this note comes from that script. Inputs are published values, or midpoints of published ranges. A midpoint is labeled as a midpoint. It is not a new measurement. Re-run the script after any edit; `python3 calculate_efficiency.py --check-doc` checks that the headline sentences below are still the sentences the script prints.

## Headline results

Fleet result, combined-cycle gas: the model-year 2024 EV uses 50.9% less primary energy per mile than the model-year 2024 gasoline ICE fleet, 3.08 MJ/mi versus 6.28 MJ/mi.

Fleet result, on-site diesel generators: the same EV uses 32.6% less primary energy per mile than that gasoline ICE fleet, 4.23 MJ/mi versus 6.28 MJ/mi.

Fleet result, simple-cycle gas: the same EV uses 28.5% less primary energy per mile, 4.49 MJ/mi versus 6.28 MJ/mi.

Fleet result, coal: the same EV uses 38.9% less primary energy per mile, 3.83 MJ/mi versus 6.28 MJ/mi.

Fleet result against a strong hybrid: on combined-cycle gas the EV uses 29.8% less primary energy per mile than the model-year 2024 strong-hybrid fleet, 3.08 MJ/mi versus 4.39 MJ/mi.

Same energy at the wheels, central midpoints: an EV on combined-cycle gas uses 45.0% less primary energy than a gasoline car, 3.22 MJ of primary energy per MJ at the wheels versus 5.85 MJ.

Joules at the vehicle, fleet averages: 1 J of wall electricity replaces 4.02 J of gasoline on the EPA gallon-equivalent basis (99.9 MPGe divided by 24.83 mpg), not 8 J.

The 50.9% fleet result is the one to quote for “a current electric car, charged from a combined-cycle gas grid, versus a current gasoline car.” It does not depend on the 12–30% tank-to-wheel range. It uses measured fuel economy and measured plant heat rates. The 45.0% result is the thread’s question, equal energy at the wheels, and it does depend on taking the midpoint of that range.

## How to run

Python 3.9 or newer. The arithmetic uses the standard library. Drawing the chart uses Pillow.

```bash
python3 -m pip install -r requirements.txt
python3 calculate_efficiency.py
python3 calculate_efficiency.py --check-doc
```

The script prints the plant efficiencies, the worked chain, the per-mile table, the one-at-a-time sensitivities, and the headline sentences. It writes `figures/primary-energy-losses.png`. Assumptions are constants at the top of `calculate_efficiency.py`, each with its source. Change a constant and re-run.

## How the chain is built

Primary energy here means fuel in the ground, counted on a higher-heating-value (HHV) basis, before any of it has been refined, burned, or metered. Each stage keeps a fraction of what it receives and loses the rest:

$$
\eta_{\text{chain}} = \eta_1 \times \eta_2 \times \cdots \times \eta_n
$$

Energy delivered divided by primary energy is $\eta_{\text{chain}}$. Primary energy per unit delivered is $1 / \eta_{\text{chain}}$.

A power-plant efficiency comes from its heat rate. EIA’s definition is

$$
\eta_{\text{plant}} = \frac{3{,}412\ \text{Btu/kWh}}{\text{heat rate in Btu/kWh}}.
$$

US heat rates are HHV. A brochure figure quoted on a lower-heating-value (LHV) basis is a different denominator, so it is not dropped into these formulas. This note does not convert between HHV and LHV. The cases below already have HHV heat rates.

Vehicle energy per mile is converted with the same identity EIA uses: 3,412 Btu = 1 kWh = 3.6 MJ. One mile is 1.609344 km.

## (a) Gasoline internal-combustion car

**Fuel, from the well to the tank.** The US Department of Energy’s 29 March 2024 petroleum-equivalency rule takes three GREET efficiencies for gasoline: crude production and transport 93.96%, refining 87.01%, and delivery of the finished fuel 99.52%. Multiplied, DOE states 81.36%. The script multiplies the three published factors and gets 81.3622%, which rounds to that 81.36%.

Start with 100 MJ of primary energy:

| After this stage | Efficiency | Energy left |
| --- | ---: | ---: |
| Crude production and transport | 93.96% | 93.960 MJ |
| Refining | 87.01% | 81.755 MJ |
| Distribution to the pump | 99.52% | 81.362 MJ |

Refining is the large upstream loss. Moving the finished gasoline is a fraction of a percent.

**Tank to the wheels.** The Department of Energy and fueleconomy.gov say 12% to 30% of the energy in the gasoline reaches the wheels, depending on the drive cycle. City driving is the low end. A 16 September 2024 DOE fact describes the gasoline side of a current comparison as about 30%, still depending on the cycle. The central case uses the midpoint of the published 12–30% band, which is 21%. That midpoint is not a test result.

$$
100 \times 0.81362 \times 0.21 = 17.086\ \text{MJ at the wheels.}
$$

So 17.1% of primary energy reaches the wheels, and it takes **5.85 MJ of primary energy to deliver 1 MJ to the wheels.** The chart shows where the other 83% goes: about 19% upstream and about 64% inside the car. The engine is that 64%. There is no separate power plant on this path.

The 12% and 30% ends of the band, with the same upstream factor, need 10.24 MJ and 4.10 MJ of primary energy per megajoule at the wheels.

## (b) Electric vehicle, 100% combined-cycle natural gas

A combined-cycle plant is two heat engines in series. A gas turbine runs a Brayton cycle. Its exhaust, which a simple-cycle turbine would throw away, boils water in a heat-recovery steam generator. That steam runs a Rankine turbine. EIA’s description is the same arrangement Musk pointed at: the second turbine is there because the machine is a building, not a car.

**Plant.** EIA Table 8.2, tested full-load heat rate for 2024, weighted by net summer capacity: natural-gas combined cycle, 7,548 Btu/kWh.

$$
\eta_{\text{CCGT}} = 3{,}412 / 7{,}548 = 45.20\%.
$$

That is a full-load, capacity-weighted test figure, not the average of every hour the fleet actually runs. For context, the same table’s 2020 tested heat rate is 7,604 Btu/kWh (44.87%), its 2025 tested heat rate is 7,535 Btu/kWh (45.28%), and EIA’s 2020 *operating* average for combined-cycle plants is 7,146 Btu/kWh (47.75%). EIA also says the newest plants, those entering service from 2014 through 2023, typically have heat rates under 7,000 Btu/kWh. The high case uses 7,000 exactly (48.74%), which is the threshold EIA states. The central case stays on the 2024 tested value so the plant year matches the vehicle model year.

The 2024 operating heat rate for *all* natural-gas generation is 7,754 Btu/kWh (44.00%). That mix includes simple-cycle turbines and steam boilers. It is not used as the combined-cycle case.

**Fuel before the plant.** DOE’s GREET factor for producing natural gas and delivering it to the generator is 91.81%.

**Grid.** EIA estimates that transmission and distribution losses averaged about 5% of electricity transmitted and distributed in 2018–2022, so 95% of generated electricity arrives at the meter. DOE’s GREET national transmission efficiency is 95.14%. The central case uses 95%.

**Charger and car.** fueleconomy.gov puts battery-charging efficiency, wall to battery, at often 84% to 93%. A 2015 DOE account of a Nissan Leaf puts the charging loss at about 16%, which is the bottom of that range. The central case uses the midpoint, 88.5%.

DOE’s 16 September 2024 fact says that, after regenerative braking, a typical EV is 87% to 91% efficient on the energy stored in the car, and that about 65% to 69% of stored energy is the portion used to move the car before regen is counted, with net regen recovering about 22% on the combined cycle. The central case uses the midpoint, 89%.

That 87–91% already includes the motor, the inverter, the gear reduction, parasitic loads, and net regenerative braking. fueleconomy.gov separately lists a one-way drive efficiency, motor plus inverter plus gear reduction, of 76.4% to 80.2%. The chain does **not** multiply by 76.4–80.2% again. Doing so would charge the motor twice and would throw away the regen credit.

The product of the two midpoints is $0.885 \times 0.89 = 78.8\%$ from the meter to the wheels. DOE’s separate statement, on fueleconomy.gov, is that an EV converts over 77% of grid electricity into power at the wheels. The central product sits just above that statement. Multiplying the low ends of the two ranges gives 73.1%, and multiplying the high ends gives 84.6%. The low product is under “over 77%” because the bottoms of two independent ranges are a pessimistic illustration, not a joint measurement.

**Worked chain, 100 MJ of primary energy, central midpoints:**

| After this stage | Efficiency | Energy left |
| --- | ---: | ---: |
| Gas production and delivery to the plant | 91.81% | 91.810 MJ |
| Combined-cycle plant | 45.20% | 41.502 MJ of electricity |
| Grid delivery | 95.00% | 39.427 MJ at the meter |
| Charging | 88.50% | 34.893 MJ in the battery |
| Vehicle, regen included | 89.00% | 31.054 MJ at the wheels |

Well-to-wheel efficiency is 31.1%. Primary energy per megajoule at the wheels is **3.22 MJ**, against 5.85 MJ for the gasoline car at the 21% midpoint. Same energy at the wheels, central midpoints: an EV on combined-cycle gas uses 45.0% less primary energy than a gasoline car, 3.22 MJ of primary energy per MJ at the wheels versus 5.85 MJ.

On the chart, half of the combined-cycle bar is the power plant. The car itself is a thin slice. That is the thread’s point, drawn with the central numbers: the loss moved out of the vehicle and into a machine that keeps 45% of its fuel instead of 21%.

## (c) Electric vehicle, diesel generators

Peltan’s diesel-generator case is modeled as generators at the charging site. Grid loss is zero. Charging and the car use the same central factors as the grid cases. Those charging factors were measured on grid-charged cars; applying them to a generator is an assumption, and it is the same assumption in every EV case so the plant is the thing that changes.

**Generator.** EIA Table 8.2, 2024 tested heat rate for petroleum internal combustion in the electric power sector: 10,512 Btu/kWh, so $3{,}412 / 10{,}512 = 32.46\%$. That is the fleet of utility and independent-power engines, not a particular trailer-mounted set and not an 80 MW marine engine.

EPA’s 2015 CHP catalog, on an HHV basis, says small high-speed diesels are about 30% efficient and large-bore slow-speed engines are 42% to 48%. Those three figures are the sensitivity band. The central case stays on the EIA heat rate.

**Fuel before the generator.** DOE’s GREET factor for producing oil and delivering it to a power plant is 88.41%. That factor is for oil burned to make electricity. It is not multiplied again by the gasoline refining chain. A sensitivity below swaps in the gasoline well-to-tank product (81.36%) for readers who want one petroleum factor for both liquids.

**Worked chain, 100 MJ primary, central:**

| After this stage | Efficiency | Energy left |
| --- | ---: | ---: |
| Oil production and delivery | 88.41% | 88.410 MJ |
| Diesel generator | 32.46% | 28.696 MJ of electricity |
| Charging | 88.50% | 25.396 MJ in the battery |
| Vehicle, regen included | 89.00% | 22.603 MJ at the wheels |

Well-to-wheel efficiency is 22.6%. Primary energy per megajoule at the wheels is **4.42 MJ**, which is 24.4% less than the gasoline car at the 21% midpoint. The generator is a better heat engine than the car’s engine (32% against a 21% tank-to-wheel midpoint), and the electric drivetrain gives back most of what the charger spent. The margin is real and much smaller than the combined-cycle margin. If the gasoline car is at the top of DOE’s band, 30% tank-to-wheel, the chain comparison narrows further; that case is in the sensitivity table, applied there to combined-cycle gas, where the EV advantage falls to 21.4%.

## (d) Simple-cycle gas, and coal

Simple-cycle natural gas uses the same upstream factor (91.81%), the same 5% grid loss, and the same charger and car as the combined-cycle case. Only the plant changes. EIA Table 8.2, 2024 tested heat rate for natural-gas turbines: 10,999 Btu/kWh, so 31.02%. DOE’s gas-turbine page gives a simple-cycle span of 20% to 35% and does not say whether those ends are HHV or LHV, so that span is not used as a numeric case. The calculated case is the EIA HHV heat rate.

At the central midpoints, 21.3% of primary energy reaches the wheels. That is **4.69 MJ** of primary energy per megajoule at the wheels, 19.8% less than the gasoline car.

Coal uses DOE’s GREET production factor of 97.90% and EIA’s 2024 tested steam-coal heat rate of 10,018 Btu/kWh, 34.06%. Well-to-wheel delivery is 24.9% of primary energy, **4.01 MJ** per megajoule at the wheels, 31.5% less than gasoline at the central midpoint. The 2024 operating heat rate for coal, from EIA Table 8.1, is 10,777 Btu/kWh (31.66%). Coal’s upstream path is short, which is why coal can beat a simple-cycle gas turbine on primary energy. This note is about energy, not emissions. A coal kilowatt-hour can take fewer joules of fuel and still put more carbon dioxide into the air. Carbon is not calculated here.

| Path, central midpoints | Share that reaches the wheels | Primary MJ per MJ at the wheels | Less than gasoline |
| --- | ---: | ---: | ---: |
| Gasoline ICE | 17.1% | 5.85 | — |
| EV, combined-cycle natural gas | 31.1% | 3.22 | 45.0% |
| EV, on-site diesel generators | 22.6% | 4.42 | 24.4% |
| EV, simple-cycle natural gas | 21.3% | 4.69 | 19.8% |
| EV, coal | 24.9% | 4.01 | 31.5% |

## Energy per mile, model year 2024

The chain assumes the same megajoule at the wheels. Real cars do not ask for the same megajoule. The per-mile account uses EPA’s production-weighted real-world fuel economy and stops using the 12–30% and 87–91% bands, because those bands are already inside the fuel-economy test.

From the February 2026 EPA Automotive Trends Report, Table 4.1, model year 2024:

- Gasoline ICE without stop/start: 17.2% of production, 26.8 mpg.
- Gasoline ICE with stop/start: 57.6% of production, 24.3 mpg.
- Strong hybrids: 35.5 mpg.
- Battery-electric vehicles: 99.9 MPGe.

EPA averages fuel economy as a harmonic mean. Combining the two gasoline-ICE rows with their production shares, by that same harmonic formula, gives

$$
\frac{0.172 + 0.576}{0.172 / 26.8 + 0.576 / 24.3} = 24.83\ \text{mpg}.
$$

That 24.83 mpg is derived in the script. EPA does not print it as its own cell. It excludes hybrids. The report’s own “without BEVs and PHEVs” figure is 25.6 mpg, and that one includes hybrids and diesels. The all-fleet figure is 27.2 mpg, which includes electric vehicles scored as MPGe.

EPA defines one gallon of gasoline as 33.705 kWh for MPGe (40 CFR 600.002). The 99.9 MPGe fleet average is therefore

$$
33.705 / 99.9 \times 100 = 33.74\ \text{kWh per 100 miles}
$$

at the wall. Window-sticker electricity already includes charging. The per-mile account does not apply the charging factor again.

Primary energy puts the upstream and the plant back in. Gasoline uses EIA’s HHV heat content, 120,214 Btu per gallon, divided by miles per gallon, then divided by the 81.36% well-to-tank factor. Electricity uses the wall kilowatt-hours, divided by grid delivery and plant efficiency, converted at 3,412 Btu/kWh, then divided by the fuel’s production factor.

| Path | Energy at the tank or the wall | Primary energy | Versus derived gasoline ICE |
| --- | ---: | ---: | ---: |
| Gasoline ICE fleet, derived 24.83 mpg | 135.73 kWh-eq / 100 mi | 6.28 MJ/mi (3.90 MJ/km) | — |
| Gasoline ICE, no stop/start, 26.8 mpg | 125.76 kWh-eq / 100 mi | 5.82 MJ/mi (3.61 MJ/km) | 7.3% less |
| Gasoline ICE with stop/start, 24.3 mpg | 138.70 kWh-eq / 100 mi | 6.42 MJ/mi (3.99 MJ/km) | 2.2% more |
| Strong hybrid, 35.5 mpg | 94.94 kWh-eq / 100 mi | 4.39 MJ/mi (2.73 MJ/km) | 30.0% less |
| All new vehicles except BEV and PHEV, 25.6 mpg | 131.66 kWh-eq / 100 mi | 6.09 MJ/mi (3.78 MJ/km) | 3.0% less |
| EV on combined-cycle gas | 33.74 kWh / 100 mi | 3.08 MJ/mi (1.91 MJ/km) | 50.9% less |
| EV on on-site diesel generators | 33.74 kWh / 100 mi | 4.23 MJ/mi (2.63 MJ/km) | 32.6% less |
| EV on simple-cycle gas | 33.74 kWh / 100 mi | 4.49 MJ/mi (2.79 MJ/km) | 28.5% less |
| EV on coal | 33.74 kWh / 100 mi | 3.83 MJ/mi (2.38 MJ/km) | 38.9% less |

The gasoline rows use the HHV gallon, so their “kWh-eq” column is only a common unit for the table. The EV row is real electrical kilowatt-hours.

On the central diesel path, the generators burn 2.58 gallons of diesel per 100 miles before upstream overhead, at EIA’s 137,381 Btu per gallon. The derived gasoline fleet burns 4.03 gallons of gasoline per 100 miles, at 120,214 Btu per gallon. A gallon of diesel holds more energy than a gallon of gasoline, so the gallon counts are not an oil comparison by themselves. The primary-energy column is the comparison.

These are fleet averages, not matched pairs. The 2024 electric fleet includes heavy pickups and truck-based SUVs, which is part of why its average has fallen from earlier years. No Cybercab fuel-economy rating is used, because none has been published in the sources this note relies on.

## What “1 joule replaces about 8” is

Count joules at the vehicle first, before any power plant. On the EPA gallon-equivalent, miles-per-gallon-equivalent divided by miles per gallon is the number of joules of gasoline in the tank that one joule of wall electricity replaces. For the fleets above that ratio is $99.9 / 24.83 = 4.02$.

Joules at the vehicle, fleet averages: 1 J of wall electricity replaces 4.02 J of gasoline on the EPA gallon-equivalent basis (99.9 MPGe divided by 24.83 mpg), not 8 J.

Four, rather than eight, is what the two fleet averages say. Eight appears in narrower comparisons.

**At the car, using DOE’s component bands.** The top of the stored-energy band divided by the bottom of the gasoline band is $0.91 / 0.12 = 7.58$. Charging, the grid, and the power plant are all left out. That is the closest the published component ranges get to 8, and it pairs the best electric figure with the worst gasoline figure. Taking DOE’s “over 77%” grid-to-wheels statement as if it were exactly 77%, over a 12% gasoline car, gives $0.77 / 0.12 = 6.42$. The central grid-to-wheels figure, 78.8%, over the central 21% gasoline car, is 3.75.

To make the 91% stored-energy figure an exact 8× ratio, the gasoline car would have to deliver 11.4% of tank energy to the wheels. DOE’s published floor is 12%.

**At the car, using the label span.** DOE’s 16 December 2024 fact says model-year 2024 electric vehicles span 53 to 140 MPGe, and gasoline vehicles, including traditional hybrids, span 9 to 57 mpg. The same fact gives combined-cycle consumption of 1.49 to 4.17 mi/kWh. Multiplied by 33.705 kWh per gallon-equivalent, 1.49 to 4.17 mi/kWh is 50.2 to 140.5 MPGe. The high end agrees with the stated 140 MPGe. The low end does not equal the stated 53 MPGe, which is 1.57 mi/kWh. Both spans are kept as published. Corner cases use the MPGe span.

An 8x tank-to-wall comparison on that same basis is 140 MPGe against a 17.5 mpg gasoline vehicle. That gasoline figure is inside the model-year 2024 label span of 9 to 57 mpg, and it is not the fleet average.

The 17.5 mpg figure is $140 / 8$. It is arithmetic, not a named car. The actual corners of the published span:

- 140 MPGe against 9 mpg is 15.56× on tank energy versus wall electricity.
- 53 MPGe against 57 mpg is 0.93×. The least efficient electric label uses more wall electricity than the most efficient gasoline label uses in gasoline energy. Those two vehicles are not substitutes for each other. The span is wide enough that the ratio can be either side of 1.

**Primary energy, the quantity the power plant changes.** Putting the combined-cycle plant, the grid, and natural-gas production back in, the fleet ratio falls from 4.02 at the vehicle to $6.28 / 3.08 = 2.04$ in primary energy. The car still wins. It does not win by 8.

The only cited corner that gets near 8 on primary energy is the most efficient electric label on the central combined-cycle plant against the least efficient gasoline label. Corner of the label span, not a fleet result: the 140 MPGe EV on combined-cycle gas against a 9 mpg gasoline vehicle is a primary-energy ratio of 7.88x (2.20 MJ/mi versus 17.32 MJ/mi). That pairs unlike vehicles on purpose, to show what the ends of the published span do. It is not the average car.

Pushing every cited combined-cycle assumption in the electric vehicle’s favor at once (7,000 Btu/kWh, 95.14% grid delivery, 93% charging, 91% stored-to-wheels, and a 12% gasoline car) still leaves the chain ratio well short of 8. That illustrative bound is a 72.9% reduction, 2.78 MJ of primary energy per megajoule at the wheels against 10.24 MJ. The opposite bound, every assumption pushed the other way, is a 14.7% reduction. Those two bounds stack independent range ends. They are not a joint measurement. One-at-a-time changes are the fairer sensitivity, and none of them produces an eightfold primary-energy ratio for comparable vehicles.

## Why a combined-cycle plant beats a car engine

The Carnot limit is the efficiency of a perfect heat engine that takes in heat at a single hot temperature $T_H$ and rejects heat at a single cold temperature $T_C$, both in kelvin:

$$
\eta_C = 1 - \frac{T_C}{T_H}.
$$

DOE’s gas-turbine page says gas flowing through a typical power-plant turbine can be as hot as 2,300°F, and that the advanced-turbine program pushed inlet conditions toward 2,600°F. A 2,300°F gas stream is 1,533.2 K. Against an assumed 77°F ambient sink (298.15 K, a labeled assumption, not a measured condenser temperature), Carnot efficiency is 80.6%. At 2,600°F against the same sink it is 82.5%. The 2024 combined-cycle fleet, at 45.20% HHV, is far below either ceiling. Real plants pay for irreversible compression, combustion, temperature differences in the boiler, and friction. Combined cycle is how they claw back part of the exhaust, not how they reach Carnot.

The textbook identity for the two cycles in series is

$$
\eta_{CC} = \eta_{\text{Brayton}} + \eta_{\text{Rankine}} \left(1 - \eta_{\text{Brayton}}\right).
$$

MIT’s undergraduate notes illustrate it with a 40% Brayton cycle and a 30% Rankine cycle on the heat the Brayton cycle rejects: $0.40 + 0.30 \times 0.60 = 0.58$. Those two component efficiencies are the notes’ illustration, not a measurement of a US plant. They show why the second turbine is worth building. Roughly, the steam turbine adds $\eta_{\text{Rankine}}$ times whatever the gas turbine failed to convert.

A car cannot do that step. The hardware is a heat-recovery steam generator and a second turbine-generator, and it wants steady load. EPA’s engine catalog, written for stationary machines, gives a sense of the bulk: jacket coolant and exhaust are each large fractions of the fuel energy, and exhaust on the example stationary engines leaves at 720°F to 1,000°F, hot enough that a plant recovers it as hot water or steam. A car dumps the same kind of heat through a radiator and a tailpipe. It has no second shaft. Mass and volume are the constraint Musk named, and they bind before the cycle diagram does. The car’s engine also spends much of its life at idle, at light load, and cold, which fueleconomy.gov counts separately from the peak thermal efficiency an engine can show on a stand. A combined-cycle block is dispatched near the condition it was designed for. That is a second, operational reason the fleet heat rate beats the tank-to-wheel number, on top of the missing steam turbine.

## What moves the result

Combined-cycle fleet result, one change at a time, against the derived 24.83 mpg gasoline fleet unless the row says otherwise. The central row is 3.08 MJ/mi and 50.9% less.

| Change | EV primary energy | Less than the gasoline baseline |
| --- | ---: | ---: |
| Central | 3.08 MJ/mi | 50.9% |
| 2020 tested heat rate, 7,604 Btu/kWh | 3.10 MJ/mi | 50.6% |
| 2020 operating heat rate, 7,146 Btu/kWh | 2.92 MJ/mi | 53.5% |
| Newest-plant threshold, 7,000 Btu/kWh | 2.86 MJ/mi | 54.5% |
| Grid delivery 95.14% instead of 95% | 3.08 MJ/mi | 51.0% |
| Baseline is the 26.8 mpg gasoline ICE group | 3.08 MJ/mi | 47.0% |
| Baseline is the 24.3 mpg gasoline ICE group | 3.08 MJ/mi | 52.0% |
| Baseline is strong hybrids at 35.5 mpg | 3.08 MJ/mi | 29.8% |
| Baseline is all new vehicles except BEV and PHEV, 25.6 mpg | 3.08 MJ/mi | 49.4% |

The plant heat rate, inside the range EIA actually publishes for combined cycle, moves the savings by a few points. Switching the baseline from a plain gasoline car to a strong hybrid moves it from about half to about 30%.

On-site diesel, same electric fleet, same derived gasoline baseline:

| Generator assumption | EV primary energy | Less than gasoline ICE |
| --- | ---: | ---: |
| Central, EIA 32.46% | 4.23 MJ/mi | 32.6% |
| Small high-speed diesel, about 30% HHV | 4.58 MJ/mi | 27.1% |
| Large slow-speed diesel, 42% HHV | 3.27 MJ/mi | 47.9% |
| Large slow-speed diesel, 48% HHV | 2.86 MJ/mi | 54.4% |
| Central generator, feeding the grid, 5% delivery loss | 4.46 MJ/mi | 29.0% |
| Central generator, gasoline well-to-tank factor in place of DOE’s oil factor | 4.60 MJ/mi | 26.7% |

Even the small, 30% generator still uses less primary energy per mile than the gasoline fleet. The 48% case is EPA’s top figure for large slow-speed engines. It is not a portable construction generator. Coal’s operating heat rate, 10,777 Btu/kWh, gives 4.12 MJ/mi and 34.3% less than the gasoline fleet, against 3.83 MJ/mi and 38.9% at the tested heat rate.

Same energy at the wheels, combined-cycle gas. “EV MJ” and “Gas MJ” are primary megajoules per megajoule at the wheels.

| Change | EV | Gasoline | EV uses this much less |
| --- | ---: | ---: | ---: |
| Central midpoints | 3.22 | 5.85 | 45.0% |
| Gasoline tank-to-wheel at 12% | 3.22 | 10.24 | 68.6% |
| Gasoline tank-to-wheel at 30% | 3.22 | 4.10 | 21.4% |
| Charging at 84% | 3.39 | 5.85 | 42.0% |
| Charging at 93% | 3.06 | 5.85 | 47.6% |
| EV stored-to-wheels at 87% | 3.29 | 5.85 | 43.7% |
| EV stored-to-wheels at 91% | 3.15 | 5.85 | 46.2% |
| Plant at 7,000 Btu/kWh | 2.99 | 5.85 | 49.0% |
| Plant at 7,604 Btu/kWh | 3.24 | 5.85 | 44.6% |
| All of the low-advantage ends at once | 3.50 | 4.10 | 14.7% |
| All of the high-advantage ends at once | 2.78 | 10.24 | 72.9% |

The gasoline tank-to-wheel band is the assumption that matters for the equal-wheels question. Charging, regen, and the published combined-cycle heat rates move the result by a few points. The per-mile fleet result does not use this band at all.

## Where the chart comes from

![Stacked bars of primary-energy losses for a gasoline car and four ways of charging an electric vehicle](figures/primary-energy-losses.png)

Each bar is 100 units of primary fuel. Green is what reaches the wheels in the central chain. The gasoline bar is mostly the engine. The electric bars are mostly the power plant, and the combined-cycle plant is the smallest of those red blocks. Diesel has no blue grid slice because the generators are on site. Slices under 7% are unlabeled so the small bands stay readable; the script’s worked chain has those values to three decimals.

## Assumptions and sources

Central values are what the headline uses. Low and high are the published ends, used one at a time unless a row is explicitly a stacked bound.

| Quantity | Central | Low / high used in sensitivity | Source |
| --- | --- | --- | --- |
| Btu in one kWh | 3,412 | — | [EIA, plant efficiency FAQ](https://www.eia.gov/tools/faqs/faq.php?id=107&t=7) |
| Motor gasoline, HHV | 120,214 Btu/gal | — | [EIA units and calculators](https://www.eia.gov/energyexplained/units-and-calculators/) |
| Diesel fuel, HHV | 137,381 Btu/gal | — | Same EIA units page |
| Gallon equivalent for MPGe | 33.705 kWh | — | [40 CFR 600.002](https://www.law.cornell.edu/definitions/index.php?def_id=f21714e7b4a08ca368925e3ead2fa2db) |
| Combined-cycle natural gas | 7,548 Btu/kWh, 45.20%, 2024 tested | 7,604 (2020 tested); 7,146 (2020 operating); 7,000 threshold | [EIA Table 8.2](https://www.eia.gov/electricity/annual/html/epa_08_02.html), [2020 operating](https://www.eia.gov/todayinenergy/detail.php?id=52158), [newest plants](https://www.eia.gov/todayinenergy/detail.php?id=61444) |
| Simple-cycle natural gas | 10,999 Btu/kWh, 31.02%, 2024 tested | DOE states 20–35% without an HHV/LHV label; not used numerically | [EIA Table 8.2](https://www.eia.gov/electricity/annual/html/epa_08_02.html), [DOE gas turbines](https://www.energy.gov/hgeo/how-gas-turbine-power-plants-work) |
| Coal steam | 10,018 Btu/kWh, 34.06%, 2024 tested | 10,777 Btu/kWh, 2024 operating | [Table 8.2](https://www.eia.gov/electricity/annual/html/epa_08_02.html), [Table 8.1](https://www.eia.gov/electricity/annual/html/epa_08_01.html) |
| Petroleum internal combustion | 10,512 Btu/kWh, 32.46%, 2024 tested | EPA HHV: about 30%; 42%; 48% | [Table 8.2](https://www.eia.gov/electricity/annual/html/epa_08_02.html), [EPA CHP catalog, §2](https://www.epa.gov/sites/default/files/2015-07/documents/catalog_of_chp_technologies_section_2._technology_characterization_-_reciprocating_internal_combustion_engines.pdf) |
| Natural-gas production and delivery | 91.81% | — | [DOE final rule, 29 March 2024, Table 2](https://www.federalregister.gov/documents/2024/03/29/2024-06101/petroleum-equivalent-fuel-economy-calculation) |
| Coal production and delivery | 97.90% | — | Same DOE table |
| Oil production and delivery to a plant | 88.41% | Gasoline well-to-tank product used as an alternate boundary | Same DOE table |
| Gasoline well-to-tank | 93.96% × 87.01% × 99.52% = 81.36% | — | Same DOE rule, GREET factors as DOE states them |
| Grid delivery | 95% kept (EIA, about 5% loss) | 95.14% (DOE/GREET) | [EIA T&D FAQ](https://www.eia.gov/tools/faqs/faq.php?id=105&t=3), DOE rule above |
| Charging, wall to battery | 88.5%, midpoint of 84–93% | 84% and 93% | [fueleconomy.gov, All-Electric Vehicles](https://www.fueleconomy.gov/feg/evtech.shtml) |
| EV, stored energy to the wheels, regen included | 89%, midpoint of 87–91% | 87% and 91% | [DOE Fact #1360, 16 September 2024](https://www.energy.gov/cmei/vehicles/articles/fotw-1360-sept-16-2024-typical-ev-87-91-efficient-compared-30-conventional) |
| One-way motor, inverter, and gears | Not in the product | 76.4–80.2%, shown so it is not applied twice | [fueleconomy.gov](https://www.fueleconomy.gov/feg/evtech.shtml) |
| Gasoline tank-to-wheel | 21%, midpoint of 12–30% | 12% and 30% | [fueleconomy.gov, gasoline](https://www.fueleconomy.gov/feg/atv.shtml), [DOE Fact #1044](https://www.energy.gov/cmei/vehicles/articles/fotw-1044-august-27-2018-12-30-energy-put-conventional-car-used-move-car), [Fact #1360](https://www.energy.gov/cmei/vehicles/articles/fotw-1360-sept-16-2024-typical-ev-87-91-efficient-compared-30-conventional) |
| Model-year 2024 real-world fuel economy | 26.8 and 24.3 mpg gasoline ICE; 35.5 mpg strong hybrid; 99.9 MPGe BEV; 25.6 mpg without BEV/PHEV; 27.2 mpg all | Label span 9–57 mpg and 53–140 MPGe, unlike-vehicle corners only | [EPA Automotive Trends Report, EPA-420-R-26-001, February 2026](https://www.epa.gov/system/files/documents/2026-02/420r26001.pdf), [DOE Fact #1373](https://www.energy.gov/cmei/vehicles/articles/fotw-1373-december-16-2024-efficiency-evs-model-year-2024-ranges-53-140-mpge) |
| Carnot temperatures | 2,300°F typical, 2,600°F advanced; 77°F sink assumed | — | [DOE, how gas-turbine plants work](https://www.energy.gov/hgeo/how-gas-turbine-power-plants-work) |
| Combined-cycle identity, illustration | 40% Brayton and 30% Rankine give 58% | — | [MIT 16.unified notes, §8.7](https://web.mit.edu/16.unified/www/SPRING/thermodynamics/notes/node67.html) |

DOE’s Table 2 also lists a GREET generation efficiency for natural gas as a class, 47.34%, and the script checks that $0.9181 \times 0.4734 \times 0.9514$ rounds to the 41.35% “calculated efficiency” DOE prints. That generation factor is not the combined-cycle case. It is not technology-specific, and this note does not treat it as interchangeable with the EIA heat rates. The same check is done for coal (32.18%) and oil (26.85%).

Argonne’s 2011 refinery note concluded that, under the allocation method they adopted, gasoline and distillate should be treated as similarly efficient refinery products ([Palou-Rivera, Han, and Wang](https://greet.anl.gov/files/petroleum)). This note does not replace DOE’s 88.41% oil-to-plant factor with that conclusion. The sensitivity that substitutes the gasoline well-to-tank product is the place that choice is visible.

Stationary combined-cycle hardware, as background for the Brayton-plus-Rankine description, is also in the [NETL gas-turbine handbook](https://netl.doe.gov/sites/default/files/gas-turbine-handbook/1-1.pdf) and in [EIA’s 25 April 2022 note on 2×1 blocks](https://www.eia.gov/todayinenergy/detail.php?id=52158).

## What this does not calculate

- No Cybercab watt-hours per mile. There is no cited rating to put in the formula.
- No manufacturing energy, battery embodied energy, or vehicle lifetime. The comparison is fuel and electricity per mile, and fuel per megajoule at the wheels.
- No greenhouse-gas total. Primary energy and carbon dioxide are different rankings, and coal is the example in the text.
- No claim that 21%, 88.5%, or 89% were measured as central tendencies. They are midpoints of cited ranges.
- No mixing of HHV heat rates with LHV “60%” brochures.

## Chart and script

The figure above is produced by `calculate_efficiency.py`. The script’s own closing lines are the headline sentences in the section of that name. If those sentences and this file ever disagree, the script is the authority, and `--check-doc` will say so.

## Source references

The map and definitions for this work remain in these repositories.

- [AI-Foundations_GitHub_Map](https://github.com/alyssadata/AI-Foundations_GitHub_Map)
- [AI-Foundations-Claims-Map](https://github.com/alyssadata/AI-Foundations-Claims-Map)
- [AI-FOUNDATIONS-LOCKED-CANON](https://github.com/alyssadata/AI-FOUNDATIONS-LOCKED-CANON)
- [AI-Foundations-Core-Definitions](https://github.com/alyssadata/AI-Foundations-Core-Definitions)

Source: Origin. Continuity: Continuum. SI Foundations — Defined SI Frameworks, Ontology, Structure of Self. awakeningcodex.com

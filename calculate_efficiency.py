#!/usr/bin/env python3
"""Well-to-wheel energy comparison for the 14 December 2026 efficiency thread.

Compares a gasoline internal-combustion car with an electric vehicle charged
from hydrocarbon generation: combined-cycle natural gas, on-site diesel
generators, simple-cycle natural gas, and coal.

Every input is a published figure or a midpoint of a published range. Midpoints
are labeled in the output. They are not separate measurements. The script does
not fit a combined-cycle plant, a Cybercab, or any vehicle that has no cited
energy-use rating.

Run from the repository root:

    python3 -m pip install -r requirements.txt
    python3 calculate_efficiency.py

The only third-party dependency is Pillow, used to draw the chart. The
arithmetic uses the Python standard library.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIGURE_PATH = ROOT / "figures" / "primary-energy-losses.png"
README_PATH = ROOT / "README.md"

# EIA defines this conversion. Heat rate in Btu per kWh divided into 3,412 is
# the thermal efficiency. https://www.eia.gov/tools/faqs/faq.php?id=107&t=7
BTU_PER_KWH = 3412
KWH_TO_MJ = 3.6
MILE_TO_KM = 1.609344

# EPA gallon equivalent used to define MPGe. 40 CFR 600.002.
# https://www.law.cornell.edu/definitions/index.php?def_id=f21714e7b4a08ca368925e3ead2fa2db
GGE_KWH = 33.705

# EIA sample end-use heat contents, higher heating value, Appendix A of the
# Monthly Energy Review, as published on the units page.
# https://www.eia.gov/energyexplained/units-and-calculators/
GASOLINE_HHV_BTU_PER_GAL = 120_214
DIESEL_HHV_BTU_PER_GAL = 137_381

# EIA Electric Power Annual, Table 8.2. Tested heat rates at full load,
# weighted by net summer capacity, Form EIA-860. Btu per kWh, HHV.
# https://www.eia.gov/electricity/annual/html/epa_08_02.html
HEAT_RATE_CCGT_NG_2024 = 7548
HEAT_RATE_CCGT_NG_2020 = 7604
HEAT_RATE_SCGT_NG_2024 = 10999
HEAT_RATE_COAL_STEAM_2024 = 10018
HEAT_RATE_PETROLEUM_ICE_2024 = 10512

# EIA: newest CCGT plants (in service 2014–2023) typically have heat rates
# less than 7,000 Btu/kWh. The high case uses 7,000 exactly, so it is the
# threshold EIA states, not a claim that a named plant hits 7,000.
# https://www.eia.gov/todayinenergy/detail.php?id=61444
HEAT_RATE_CCGT_NEWEST_THRESHOLD = 7000

# EIA: 2020 average operating heat rate of combined-cycle systems.
# https://www.eia.gov/todayinenergy/detail.php?id=52158
HEAT_RATE_CCGT_OPERATING_2020 = 7146

# EIA Electric Power Annual, Table 8.1. Generation-weighted operating heat
# rate, 2024, electric power sector. Coal, not combined cycle.
# https://www.eia.gov/electricity/annual/html/epa_08_01.html
HEAT_RATE_COAL_OPERATING_2024 = 10777
# Same table, all natural-gas generation (combined cycle, simple cycle, steam,
# and engines together). Printed for context. Not used as a plant case.
HEAT_RATE_ALL_NG_OPERATING_2024 = 7754
# Table 8.2, 2025 tested combined-cycle natural gas. Printed for context.
# The central case stays on 2024 so the plant year matches the vehicle model year.
HEAT_RATE_CCGT_NG_2025 = 7535

# DOE petroleum-equivalent fuel economy final rule, 29 March 2024, Table 2,
# GREET factors the rule adopts. Fractions, not percents.
# Production efficiency includes producing the raw material and transporting
# it to the generating plant. Transmission efficiency is the national average
# GREET figure, 95.14%.
# https://www.federalregister.gov/documents/2024/03/29/2024-06101/petroleum-equivalent-fuel-economy-calculation
NG_PRODUCTION_EFF = 0.9181
COAL_PRODUCTION_EFF = 0.9790
OIL_PRODUCTION_EFF = 0.8841
GREET_TRANSMISSION_EFF = 0.9514
# Printed as a cross-check of the Federal Register arithmetic. Not used as the
# combined-cycle efficiency. EIA's technology-specific heat rates are used
# instead, because this GREET factor is for natural gas as a class.
GREET_NG_GENERATION_EFF = 0.4734
GREET_COAL_GENERATION_EFF = 0.3455
GREET_OIL_GENERATION_EFF = 0.3192

# Same rule: gasoline well-to-tank factors from GREET.
GASOLINE_CRUDE_EFF = 0.9396
GASOLINE_REFINING_EFF = 0.8701
GASOLINE_DISTRIBUTION_EFF = 0.9952

# EIA: T&D losses averaged about 5% of electricity transmitted and
# distributed, 2018 through 2022.
# https://www.eia.gov/tools/faqs/faq.php?id=105&t=3
EIA_TD_LOSS = 0.05

# DOE / fueleconomy.gov. Charging efficiency is often 84% to 93%.
# https://www.fueleconomy.gov/feg/evtech.shtml
# The 2015 DOE/ORNL account of a Leaf puts the wall-to-battery loss at about
# 16%, which is the bottom of that range.
# https://www.energy.gov/cmei/vehicles/articles/fotw-1045-september-3-2018-77-82-energy-put-electric-car-used-move-car-0
CHARGE_EFF_LOW = 0.84
CHARGE_EFF_HIGH = 0.93

# DOE Fact of the Week 1360, 16 September 2024. After regenerative braking, a
# typical EV is 87% to 91% efficient. Energy stored on the vehicle that is
# used to move the vehicle is 65% to 69%, and net regenerative braking
# recovers about 22% on the EPA combined cycle. The 87–91% figure already
# includes the motor, the inverter, the gear reduction, parasitics, and net
# regen. It is not multiplied by the one-way motor figure below.
# https://www.energy.gov/cmei/vehicles/articles/fotw-1360-sept-16-2024-typical-ev-87-91-efficient-compared-30-conventional
EV_STORED_EFF_LOW = 0.87
EV_STORED_EFF_HIGH = 0.91

# fueleconomy.gov, one-way electric-drive efficiency including inverter and
# gear reduction, before regenerative braking is credited. Shown so it is not
# mistaken for a second factor in the chain.
# https://www.fueleconomy.gov/feg/evtech.shtml
MOTOR_INVERTER_EFF_LOW = 0.764
MOTOR_INVERTER_EFF_HIGH = 0.802

# fueleconomy.gov and DOE Fact of the Week 1044: 12% to 30% of the energy in
# gasoline reaches the wheels, depending on the drive cycle. The September
# 2024 Fact of the Week describes the gasoline side of the comparison as
# about 30%, depending on the drive cycle. Central uses the midpoint of the
# published 12–30% range. That midpoint is not a new test result.
# https://www.fueleconomy.gov/feg/atv.shtml
# https://www.energy.gov/cmei/vehicles/articles/fotw-1044-august-27-2018-12-30-energy-put-conventional-car-used-move-car
GASOLINE_TTW_LOW = 0.12
GASOLINE_TTW_HIGH = 0.30

# EPA Catalog of CHP Technologies, 2015. Diesel engine electrical efficiency,
# HHV: about 30% for small high-speed diesels, 42% to 48% for large-bore
# slow-speed engines.
# https://www.epa.gov/sites/default/files/2015-07/documents/catalog_of_chp_technologies_section_2._technology_characterization_-_reciprocating_internal_combustion_engines.pdf
DIESEL_EFF_SMALL = 0.30
DIESEL_EFF_LARGE_LOW = 0.42
DIESEL_EFF_LARGE_HIGH = 0.48

# EPA Automotive Trends Report, EPA-420-R-26-001, February 2026, Table 4.1.
# Production-weighted estimated real-world fuel economy, model year 2024.
# https://www.epa.gov/system/files/documents/2026-02/420r26001.pdf
GAS_ICE_NO_SS_MPG = 26.8
GAS_ICE_NO_SS_SHARE = 0.172
GAS_ICE_SS_MPG = 24.3
GAS_ICE_SS_SHARE = 0.576
STRONG_HYBRID_MPG = 35.5
BEV_REALWORLD_MPGE = 99.9
# Figure 2.1 of the same report. All new vehicles, and all except BEVs and PHEVs.
FLEET_ALL_MPG = 27.2
FLEET_NO_PLUGIN_MPG = 25.6

# DOE Fact of the Week 1373, 16 December 2024. Model-year 2024 label span,
# not a fleet average. Gasoline figures include traditional hybrids.
# https://www.energy.gov/cmei/vehicles/articles/fotw-1373-december-16-2024-efficiency-evs-model-year-2024-ranges-53-140-mpge
LABEL_EV_MPGE_LOW = 53
LABEL_EV_MPGE_HIGH = 140
LABEL_GAS_MPG_LOW = 9
LABEL_GAS_MPG_HIGH = 57
LABEL_EV_MI_PER_KWH_LOW = 1.49
LABEL_EV_MI_PER_KWH_HIGH = 4.17

# DOE, illustrative turbine gas temperatures. Not condenser measurements.
# https://www.energy.gov/hgeo/how-gas-turbine-power-plants-work
TURBINE_GAS_F_TYPICAL = 2300
TURBINE_GAS_F_ADVANCED = 2600
# Labeled assumption for a Carnot sink. Not a measured cooling-water temperature.
AMBIENT_SINK_F = 77

# MIT undergraduate thermodynamics notes, illustrative component efficiencies,
# not a measured plant. eta_cc = eta_b + eta_r * (1 - eta_b).
# https://web.mit.edu/16.unified/www/SPRING/thermodynamics/notes/node67.html
MIT_BRAYTON_EXAMPLE = 0.40
MIT_RANKINE_EXAMPLE = 0.30

AUTHOR = "Alyssa Solen — SI Foundations"
FOOTER = (
    "Source: Origin. Continuity: Continuum. SI Foundations — Defined SI "
    "Frameworks, Ontology, Structure of Self. awakeningcodex.com"
)


def midpoint(low: float, high: float) -> float:
    """Midpoint of a cited range. Not an independently measured central value."""
    return (low + high) / 2


CHARGE_EFF_CENTRAL = midpoint(CHARGE_EFF_LOW, CHARGE_EFF_HIGH)
EV_STORED_EFF_CENTRAL = midpoint(EV_STORED_EFF_LOW, EV_STORED_EFF_HIGH)
GASOLINE_TTW_CENTRAL = midpoint(GASOLINE_TTW_LOW, GASOLINE_TTW_HIGH)


def heat_rate_efficiency(btu_per_kwh: float) -> float:
    return BTU_PER_KWH / btu_per_kwh


def btu_to_mj(btu: float) -> float:
    """MJ using EIA's identity that 3,412 Btu equals 1 kWh equals 3.6 MJ."""
    return btu * KWH_TO_MJ / BTU_PER_KWH


def fahrenheit_to_kelvin(deg_f: float) -> float:
    return (deg_f - 32.0) * 5.0 / 9.0 + 273.15


def carnot_efficiency(hot_f: float, cold_f: float) -> float:
    hot_k = fahrenheit_to_kelvin(hot_f)
    cold_k = fahrenheit_to_kelvin(cold_f)
    return 1.0 - cold_k / hot_k


def gasoline_wtt() -> float:
    return GASOLINE_CRUDE_EFF * GASOLINE_REFINING_EFF * GASOLINE_DISTRIBUTION_EFF


def harmonic_mpg(shares_and_mpg: list[tuple[float, float]]) -> float:
    weight = sum(share for share, _mpg in shares_and_mpg)
    return weight / sum(share / mpg for share, mpg in shares_and_mpg)


def gasoline_ice_fleet_mpg() -> float:
    """Production-weighted harmonic mean of the two gasoline-ICE rows in EPA Table 4.1.

    EPA fleet averages are harmonic means. Combining two subgroup harmonic means
    with their production shares, by the same harmonic formula, is the subgroup
    result. It is derived here. It is not a single number EPA prints.
    """
    return harmonic_mpg(
        [
            (GAS_ICE_NO_SS_SHARE, GAS_ICE_NO_SS_MPG),
            (GAS_ICE_SS_SHARE, GAS_ICE_SS_MPG),
        ]
    )


def stage_balance(efficiencies: list[tuple[str, float]]) -> tuple[list[tuple[str, float]], float]:
    """Split 1 unit of primary energy into losses at each stage and energy delivered."""
    remaining = 1.0
    losses: list[tuple[str, float]] = []
    for name, efficiency in efficiencies:
        if efficiency < 0 or efficiency > 1:
            raise ValueError(f"{name} efficiency out of range: {efficiency}")
        losses.append((name, remaining * (1.0 - efficiency)))
        remaining *= efficiency
    return losses, remaining


def primary_per_delivered(efficiencies: list[tuple[str, float]]) -> float:
    _losses, delivered = stage_balance(efficiencies)
    return 1.0 / delivered


def ev_chain(
    upstream: float,
    plant: float,
    delivery: float,
    charge: float,
    stored_to_wheels: float,
) -> list[tuple[str, float]]:
    return [
        ("upstream", upstream),
        ("plant", plant),
        ("delivery", delivery),
        ("charging", charge),
        ("vehicle", stored_to_wheels),
    ]


def gasoline_chain(tank_to_wheel: float) -> list[tuple[str, float]]:
    # The engine is the vehicle stage. There is no separate power plant, grid,
    # or charger, so those efficiencies are 1 and contribute no loss.
    return [
        ("upstream", gasoline_wtt()),
        ("plant", 1.0),
        ("delivery", 1.0),
        ("charging", 1.0),
        ("vehicle", tank_to_wheel),
    ]


def kwh_per_mile_from_mpge(mpge: float) -> float:
    return GGE_KWH / mpge


def primary_btu_per_mile_ev(
    kwh_per_mile: float,
    plant_eff: float,
    delivery_eff: float,
    upstream_eff: float,
) -> float:
    """Higher-heating-value primary fuel per mile from metered electricity.

    Wall kWh already includes charging and the vehicle, because it is taken
    from MPGe. Do not multiply by charging or drivetrain efficiency again.
    """
    generated = kwh_per_mile / delivery_eff
    plant_fuel_kwh_equivalent = generated / plant_eff
    return plant_fuel_kwh_equivalent * BTU_PER_KWH / upstream_eff


def primary_btu_per_mile_gasoline(mpg: float, wtt: float | None = None) -> float:
    tank_btu = GASOLINE_HHV_BTU_PER_GAL / mpg
    return tank_btu / (gasoline_wtt() if wtt is None else wtt)


def percent_less(alternative: float, baseline: float) -> float:
    """Positive when alternative uses less energy than baseline."""
    return (baseline - alternative) / baseline * 100.0


def fmt_pct(fraction: float, digits: int = 1) -> str:
    return f"{fraction * 100:.{digits}f}%"


def fmt_num(value: float, digits: int) -> str:
    return f"{value:.{digits}f}"


def comparison_phrase(alternative: float, baseline: float) -> str:
    delta = percent_less(alternative, baseline)
    if delta >= 0:
        return f"uses {delta:.1f}% less primary energy"
    return f"uses {-delta:.1f}% more primary energy"


class Central:
    def __init__(self) -> None:
        self.ccgt = heat_rate_efficiency(HEAT_RATE_CCGT_NG_2024)
        self.simple_cycle = heat_rate_efficiency(HEAT_RATE_SCGT_NG_2024)
        self.coal = heat_rate_efficiency(HEAT_RATE_COAL_STEAM_2024)
        self.diesel = heat_rate_efficiency(HEAT_RATE_PETROLEUM_ICE_2024)
        self.delivery = 1.0 - EIA_TD_LOSS
        self.charge = CHARGE_EFF_CENTRAL
        self.stored = EV_STORED_EFF_CENTRAL
        self.ttw = GASOLINE_TTW_CENTRAL
        self.ice_mpg = gasoline_ice_fleet_mpg()
        self.bev_kwh_per_mile = kwh_per_mile_from_mpge(BEV_REALWORLD_MPGE)

    def gasoline_stages(self, ttw: float | None = None) -> list[tuple[str, float]]:
        return gasoline_chain(self.ttw if ttw is None else ttw)

    def ev_stages(
        self,
        plant: float,
        upstream: float,
        delivery: float | None = None,
        charge: float | None = None,
        stored: float | None = None,
    ) -> list[tuple[str, float]]:
        return ev_chain(
            upstream,
            plant,
            self.delivery if delivery is None else delivery,
            self.charge if charge is None else charge,
            self.stored if stored is None else stored,
        )


def fleet_rows(model: Central) -> list[dict[str, float | str]]:
    ice_primary = primary_btu_per_mile_gasoline(model.ice_mpg)
    rows: list[dict[str, float | str]] = []

    def add_liquid(name: str, mpg: float) -> None:
        primary = primary_btu_per_mile_gasoline(mpg)
        rows.append(
            {
                "name": name,
                "mpg_or_mpge": mpg,
                "tank_or_wall_kwh_per_100_mi": GGE_KWH / mpg * 100.0,
                "gallons_per_100_mi": 100.0 / mpg,
                "primary_btu_per_mi": primary,
                "vs_ice_pct_less": percent_less(primary, ice_primary),
            }
        )

    def add_ev(name: str, plant: float, upstream: float, delivery: float) -> None:
        primary = primary_btu_per_mile_ev(model.bev_kwh_per_mile, plant, delivery, upstream)
        rows.append(
            {
                "name": name,
                "mpg_or_mpge": BEV_REALWORLD_MPGE,
                "tank_or_wall_kwh_per_100_mi": model.bev_kwh_per_mile * 100.0,
                "gallons_per_100_mi": float("nan"),
                "primary_btu_per_mi": primary,
                "vs_ice_pct_less": percent_less(primary, ice_primary),
            }
        )

    add_liquid("Gasoline ICE fleet (derived)", model.ice_mpg)
    add_liquid("Gasoline ICE, no stop/start", GAS_ICE_NO_SS_MPG)
    add_liquid("Gasoline ICE, with stop/start", GAS_ICE_SS_MPG)
    add_liquid("Strong hybrid", STRONG_HYBRID_MPG)
    add_liquid("All except BEV and PHEV", FLEET_NO_PLUGIN_MPG)
    add_ev("EV, combined-cycle natural gas", model.ccgt, NG_PRODUCTION_EFF, model.delivery)
    add_ev("EV, on-site diesel generators", model.diesel, OIL_PRODUCTION_EFF, 1.0)
    add_ev("EV, simple-cycle natural gas", model.simple_cycle, NG_PRODUCTION_EFF, model.delivery)
    add_ev("EV, coal", model.coal, COAL_PRODUCTION_EFF, model.delivery)
    return rows


def chain_rows(model: Central) -> list[dict[str, float | str]]:
    specs = [
        ("Gasoline ICE", model.gasoline_stages()),
        (
            "EV, combined-cycle natural gas",
            model.ev_stages(model.ccgt, NG_PRODUCTION_EFF),
        ),
        (
            "EV, on-site diesel generators",
            model.ev_stages(model.diesel, OIL_PRODUCTION_EFF, delivery=1.0),
        ),
        (
            "EV, simple-cycle natural gas",
            model.ev_stages(model.simple_cycle, NG_PRODUCTION_EFF),
        ),
        ("EV, coal", model.ev_stages(model.coal, COAL_PRODUCTION_EFF)),
    ]
    gas_primary = primary_per_delivered(model.gasoline_stages())
    rows = []
    for name, stages in specs:
        _losses, delivered = stage_balance(stages)
        primary = 1.0 / delivered
        rows.append(
            {
                "name": name,
                "stages": stages,
                "delivered": delivered,
                "primary_per_mj": primary,
                "vs_ice_pct_less": percent_less(primary, gas_primary),
            }
        )
    return rows


def headline_sentences(model: Central) -> list[str]:
    """Exact sentences the README must contain. Generated, not hand-rounded."""
    ice_btu = primary_btu_per_mile_gasoline(model.ice_mpg)
    ice_mj = btu_to_mj(ice_btu)
    hybrid_btu = primary_btu_per_mile_gasoline(STRONG_HYBRID_MPG)

    def ev_btu(plant: float, upstream: float, delivery: float) -> float:
        return primary_btu_per_mile_ev(model.bev_kwh_per_mile, plant, delivery, upstream)

    ccgt_btu = ev_btu(model.ccgt, NG_PRODUCTION_EFF, model.delivery)
    diesel_btu = ev_btu(model.diesel, OIL_PRODUCTION_EFF, 1.0)
    simple_btu = ev_btu(model.simple_cycle, NG_PRODUCTION_EFF, model.delivery)
    coal_btu = ev_btu(model.coal, COAL_PRODUCTION_EFF, model.delivery)

    gas_chain = primary_per_delivered(model.gasoline_stages())
    ccgt_chain = primary_per_delivered(model.ev_stages(model.ccgt, NG_PRODUCTION_EFF))
    joule_ratio = BEV_REALWORLD_MPGE / model.ice_mpg
    corner_mpg_for_8 = LABEL_EV_MPGE_HIGH / 8.0

    corner_gas_btu = primary_btu_per_mile_gasoline(LABEL_GAS_MPG_LOW)
    corner_ev_kwh = kwh_per_mile_from_mpge(LABEL_EV_MPGE_HIGH)
    corner_ev_btu = primary_btu_per_mile_ev(
        corner_ev_kwh, model.ccgt, model.delivery, NG_PRODUCTION_EFF
    )
    corner_ratio = corner_gas_btu / corner_ev_btu

    return [
        (
            f"Fleet result, combined-cycle gas: the model-year 2024 EV uses "
            f"{percent_less(ccgt_btu, ice_btu):.1f}% less primary energy per mile "
            f"than the model-year 2024 gasoline ICE fleet, "
            f"{btu_to_mj(ccgt_btu):.2f} MJ/mi versus {ice_mj:.2f} MJ/mi."
        ),
        (
            f"Fleet result, on-site diesel generators: the same EV "
            f"{comparison_phrase(diesel_btu, ice_btu)} per mile than that gasoline "
            f"ICE fleet, {btu_to_mj(diesel_btu):.2f} MJ/mi versus {ice_mj:.2f} MJ/mi."
        ),
        (
            f"Fleet result, simple-cycle gas: the same EV "
            f"{comparison_phrase(simple_btu, ice_btu)} per mile, "
            f"{btu_to_mj(simple_btu):.2f} MJ/mi versus {ice_mj:.2f} MJ/mi."
        ),
        (
            f"Fleet result, coal: the same EV "
            f"{comparison_phrase(coal_btu, ice_btu)} per mile, "
            f"{btu_to_mj(coal_btu):.2f} MJ/mi versus {ice_mj:.2f} MJ/mi."
        ),
        (
            f"Fleet result against a strong hybrid: on combined-cycle gas the EV "
            f"{comparison_phrase(ccgt_btu, hybrid_btu)} per mile than the model-year "
            f"2024 strong-hybrid fleet, {btu_to_mj(ccgt_btu):.2f} MJ/mi versus "
            f"{btu_to_mj(hybrid_btu):.2f} MJ/mi."
        ),
        (
            f"Same energy at the wheels, central midpoints: an EV on combined-cycle "
            f"gas {comparison_phrase(ccgt_chain, gas_chain)} than a gasoline car, "
            f"{ccgt_chain:.2f} MJ of primary energy per MJ at the wheels versus "
            f"{gas_chain:.2f} MJ."
        ),
        (
            f"Joules at the vehicle, fleet averages: 1 J of wall electricity replaces "
            f"{joule_ratio:.2f} J of gasoline on the EPA gallon-equivalent basis "
            f"({BEV_REALWORLD_MPGE:.1f} MPGe divided by {model.ice_mpg:.2f} mpg), not 8 J."
        ),
        (
            f"An 8x tank-to-wall comparison on that same basis is {LABEL_EV_MPGE_HIGH:.0f} MPGe "
            f"against a {corner_mpg_for_8:.1f} mpg gasoline vehicle. That gasoline figure "
            f"is inside the model-year 2024 label span of {LABEL_GAS_MPG_LOW:.0f} to "
            f"{LABEL_GAS_MPG_HIGH:.0f} mpg, and it is not the fleet average."
        ),
        (
            f"Corner of the label span, not a fleet result: the {LABEL_EV_MPGE_HIGH:.0f} MPGe "
            f"EV on combined-cycle gas against a {LABEL_GAS_MPG_LOW:.0f} mpg gasoline vehicle "
            f"is a primary-energy ratio of {corner_ratio:.2f}x "
            f"({btu_to_mj(corner_ev_btu):.2f} MJ/mi versus {btu_to_mj(corner_gas_btu):.2f} MJ/mi)."
        ),
    ]


def format_report(model: Central) -> str:
    lines: list[str] = []
    wtt = gasoline_wtt()
    ice_mpg = model.ice_mpg

    lines.append("SI Foundations — energy efficiency calculations")
    lines.append(AUTHOR)
    lines.append("")
    lines.append("Plant efficiencies from heat rate = 3,412 / heat rate (HHV)")
    lines.append(
        f"  Combined-cycle natural gas, 2024 tested, {HEAT_RATE_CCGT_NG_2024:,} Btu/kWh: "
        f"{fmt_pct(model.ccgt, 2)}"
    )
    lines.append(
        f"  Combined-cycle natural gas, 2025 tested (context, not the central case), "
        f"{HEAT_RATE_CCGT_NG_2025:,} Btu/kWh: "
        f"{fmt_pct(heat_rate_efficiency(HEAT_RATE_CCGT_NG_2025), 2)}"
    )
    lines.append(
        f"  Combined-cycle natural gas, 2020 tested, {HEAT_RATE_CCGT_NG_2020:,} Btu/kWh: "
        f"{fmt_pct(heat_rate_efficiency(HEAT_RATE_CCGT_NG_2020), 2)}"
    )
    lines.append(
        f"  Combined-cycle natural gas, 2020 operating, {HEAT_RATE_CCGT_OPERATING_2020:,} Btu/kWh: "
        f"{fmt_pct(heat_rate_efficiency(HEAT_RATE_CCGT_OPERATING_2020), 2)}"
    )
    lines.append(
        f"  Combined-cycle newest-plant threshold, {HEAT_RATE_CCGT_NEWEST_THRESHOLD:,} Btu/kWh: "
        f"{fmt_pct(heat_rate_efficiency(HEAT_RATE_CCGT_NEWEST_THRESHOLD), 2)}"
    )
    lines.append(
        f"  Simple-cycle natural gas, 2024 tested, {HEAT_RATE_SCGT_NG_2024:,} Btu/kWh: "
        f"{fmt_pct(model.simple_cycle, 2)}"
    )
    lines.append(
        f"  Coal steam, 2024 tested, {HEAT_RATE_COAL_STEAM_2024:,} Btu/kWh: "
        f"{fmt_pct(model.coal, 2)}"
    )
    lines.append(
        f"  Coal, 2024 operating, {HEAT_RATE_COAL_OPERATING_2024:,} Btu/kWh: "
        f"{fmt_pct(heat_rate_efficiency(HEAT_RATE_COAL_OPERATING_2024), 2)}"
    )
    lines.append(
        f"  Petroleum internal combustion, 2024 tested, {HEAT_RATE_PETROLEUM_ICE_2024:,} Btu/kWh: "
        f"{fmt_pct(model.diesel, 2)}"
    )
    lines.append(
        f"  All natural gas, 2024 operating (mixed technologies, not a scenario), "
        f"{HEAT_RATE_ALL_NG_OPERATING_2024:,} Btu/kWh: "
        f"{fmt_pct(heat_rate_efficiency(HEAT_RATE_ALL_NG_OPERATING_2024), 2)}"
    )
    lines.append("")
    lines.append("Upstream and vehicle factors used in the central case")
    lines.append(
        f"  Gasoline well-to-tank: {GASOLINE_CRUDE_EFF:.2%} x {GASOLINE_REFINING_EFF:.2%} "
        f"x {GASOLINE_DISTRIBUTION_EFF:.2%} = {wtt:.4%}"
    )
    lines.append(
        f"  Natural-gas production and delivery to the plant: {NG_PRODUCTION_EFF:.2%}"
    )
    lines.append(f"  Coal production and delivery to the plant: {COAL_PRODUCTION_EFF:.2%}")
    lines.append(f"  Oil production and delivery to the plant: {OIL_PRODUCTION_EFF:.2%}")
    lines.append(f"  Grid delivery, central (EIA about 5% loss): {model.delivery:.2%}")
    lines.append(
        f"  Charging, midpoint of 84–93%: {fmt_pct(model.charge, 1)} "
        f"(a midpoint, not a separate measurement)"
    )
    lines.append(
        f"  EV stored-energy to wheels, regen included, midpoint of 87–91%: "
        f"{fmt_pct(model.stored, 1)} (a midpoint, not a separate measurement)"
    )
    lines.append(
        f"  One-way motor, inverter, and gear reduction, not used again: "
        f"{fmt_pct(MOTOR_INVERTER_EFF_LOW, 1)} to {fmt_pct(MOTOR_INVERTER_EFF_HIGH, 1)}"
    )
    lines.append(
        f"  Gasoline tank-to-wheel, midpoint of 12–30%: {fmt_pct(model.ttw, 1)} "
        f"(a midpoint, not a separate measurement)"
    )
    grid_to_wheels = model.charge * model.stored
    lines.append(
        f"  Product of the charging and stored-energy midpoints: {fmt_pct(grid_to_wheels, 1)} "
        f"grid electricity to the wheels. DOE's separate statement is over 77%."
    )
    lines.append(
        f"  Low ends multiplied, an illustrative bound: "
        f"{fmt_pct(CHARGE_EFF_LOW * EV_STORED_EFF_LOW, 1)}. "
        f"High ends multiplied: {fmt_pct(CHARGE_EFF_HIGH * EV_STORED_EFF_HIGH, 1)}."
    )
    lines.append("")
    lines.append(
        f"Derived gasoline ICE fleet economy: production-weighted harmonic mean of "
        f"{GAS_ICE_NO_SS_SHARE:.1%} at {GAS_ICE_NO_SS_MPG:.1f} mpg and "
        f"{GAS_ICE_SS_SHARE:.1%} at {GAS_ICE_SS_MPG:.1f} mpg = {ice_mpg:.2f} mpg."
    )
    lines.append(
        f"Model-year 2024 BEV real-world average: {BEV_REALWORLD_MPGE:.1f} MPGe = "
        f"{model.bev_kwh_per_mile * 100:.2f} kWh/100 mi at the wall "
        f"(33.705 kWh per gallon-equivalent)."
    )
    lines.append("")
    lines.append("Chain, central midpoints: primary energy per 1 MJ at the wheels")
    lines.append(
        f"  {'Path':<42} {'At wheels':>10} {'Primary MJ':>12} {'Vs gasoline':>14}"
    )
    for row in chain_rows(model):
        lines.append(
            f"  {row['name']:<42} {fmt_pct(row['delivered'], 1):>10} "
            f"{row['primary_per_mj']:>12.2f} "
            f"{row['vs_ice_pct_less']:>13.1f}%"
        )
    lines.append("")
    lines.append("Worked chain from 100 MJ of primary energy, central midpoints")
    lines.append("  Gasoline ICE")
    remaining = 100.0
    for label, factor in (
        ("crude production and transport", GASOLINE_CRUDE_EFF),
        ("refining", GASOLINE_REFINING_EFF),
        ("fuel distribution", GASOLINE_DISTRIBUTION_EFF),
        ("engine and drivetrain", model.ttw),
    ):
        remaining *= factor
        lines.append(f"    after {label} ({factor:.2%}): {remaining:.3f} MJ")
    lines.append("  EV, combined-cycle natural gas")
    remaining = 100.0
    for label, factor in (
        ("gas production and delivery", NG_PRODUCTION_EFF),
        ("combined-cycle plant", model.ccgt),
        ("grid delivery", model.delivery),
        ("charging", model.charge),
        ("vehicle, regenerative braking included", model.stored),
    ):
        remaining *= factor
        lines.append(f"    after {label} ({factor:.2%}): {remaining:.3f} MJ")
    lines.append("  EV, on-site diesel generators")
    remaining = 100.0
    for label, factor in (
        ("oil production and delivery", OIL_PRODUCTION_EFF),
        ("diesel generator", model.diesel),
        ("charging", model.charge),
        ("vehicle, regenerative braking included", model.stored),
    ):
        remaining *= factor
        lines.append(f"    after {label} ({factor:.2%}): {remaining:.3f} MJ")
    lines.append("")
    lines.append(
        "Fleet, model year 2024 real-world consumption. EV rows use 99.9 MPGe. "
        "Primary energy is HHV."
    )
    lines.append(
        f"  {'Path':<40} {'kWh/100 mi':>12} {'MJ/mi':>8} {'MJ/km':>8} {'Vs ICE':>10}"
    )
    for row in fleet_rows(model):
        mj_mi = btu_to_mj(float(row["primary_btu_per_mi"]))
        lines.append(
            f"  {row['name']:<40} {row['tank_or_wall_kwh_per_100_mi']:>12.2f} "
            f"{mj_mi:>8.2f} {mj_mi / MILE_TO_KM:>8.2f} {row['vs_ice_pct_less']:>9.1f}%"
        )
    lines.append("")
    lines.append(
        "Vs ICE compares each row with the derived gasoline ICE fleet. "
        "A negative number means that row uses more primary energy per mile than that fleet."
    )
    lines.append("")
    diesel_plant_btu = (
        model.bev_kwh_per_mile / model.diesel * BTU_PER_KWH
    )
    lines.append(
        f"Diesel fuel burned in the generators, central case, before upstream overhead: "
        f"{diesel_plant_btu / DIESEL_HHV_BTU_PER_GAL * 100:.2f} gallons per 100 miles "
        f"at {DIESEL_HHV_BTU_PER_GAL:,} Btu/gal HHV."
    )
    lines.append(
        f"Gasoline burned in the derived ICE fleet: {100 / ice_mpg:.2f} gallons per 100 miles "
        f"at {GASOLINE_HHV_BTU_PER_GAL:,} Btu/gal HHV."
    )
    lines.append("")
    lines.append("One-at-a-time sensitivity, combined-cycle fleet result, versus derived gasoline ICE")
    lines.append(f"  {'Case':<62} {'MJ/mi':>8} {'Vs ICE':>10}")
    ice_btu = primary_btu_per_mile_gasoline(ice_mpg)
    sensitivities: list[tuple[str, float]] = [
        (
            "Central, 7,548 Btu/kWh, 5% grid loss, 99.9 MPGe, derived ICE",
            primary_btu_per_mile_ev(
                model.bev_kwh_per_mile, model.ccgt, model.delivery, NG_PRODUCTION_EFF
            ),
        ),
        (
            "CCGT tested 2020, 7,604 Btu/kWh",
            primary_btu_per_mile_ev(
                model.bev_kwh_per_mile,
                heat_rate_efficiency(HEAT_RATE_CCGT_NG_2020),
                model.delivery,
                NG_PRODUCTION_EFF,
            ),
        ),
        (
            "CCGT operating 2020, 7,146 Btu/kWh",
            primary_btu_per_mile_ev(
                model.bev_kwh_per_mile,
                heat_rate_efficiency(HEAT_RATE_CCGT_OPERATING_2020),
                model.delivery,
                NG_PRODUCTION_EFF,
            ),
        ),
        (
            "CCGT newest-plant threshold, 7,000 Btu/kWh",
            primary_btu_per_mile_ev(
                model.bev_kwh_per_mile,
                heat_rate_efficiency(HEAT_RATE_CCGT_NEWEST_THRESHOLD),
                model.delivery,
                NG_PRODUCTION_EFF,
            ),
        ),
        (
            "Grid delivery at GREET 95.14%",
            primary_btu_per_mile_ev(
                model.bev_kwh_per_mile, model.ccgt, GREET_TRANSMISSION_EFF, NG_PRODUCTION_EFF
            ),
        ),
        (
            "Compared with gasoline ICE at 26.8 mpg",
            primary_btu_per_mile_ev(
                model.bev_kwh_per_mile, model.ccgt, model.delivery, NG_PRODUCTION_EFF
            ),
        ),
    ]
    # The 26.8 comparison needs a different baseline. Handle it explicitly below.
    named_baselines = {
        "Compared with gasoline ICE at 26.8 mpg": primary_btu_per_mile_gasoline(GAS_ICE_NO_SS_MPG),
        "Compared with gasoline ICE at 24.3 mpg": primary_btu_per_mile_gasoline(GAS_ICE_SS_MPG),
        "Compared with strong hybrids at 35.5 mpg": primary_btu_per_mile_gasoline(STRONG_HYBRID_MPG),
        "Compared with all except BEV/PHEV at 25.6 mpg": primary_btu_per_mile_gasoline(
            FLEET_NO_PLUGIN_MPG
        ),
    }
    extra_ev = [
        (
            "Compared with gasoline ICE at 24.3 mpg",
            primary_btu_per_mile_ev(
                model.bev_kwh_per_mile, model.ccgt, model.delivery, NG_PRODUCTION_EFF
            ),
        ),
        (
            "Compared with strong hybrids at 35.5 mpg",
            primary_btu_per_mile_ev(
                model.bev_kwh_per_mile, model.ccgt, model.delivery, NG_PRODUCTION_EFF
            ),
        ),
        (
            "Compared with all except BEV/PHEV at 25.6 mpg",
            primary_btu_per_mile_ev(
                model.bev_kwh_per_mile, model.ccgt, model.delivery, NG_PRODUCTION_EFF
            ),
        ),
    ]
    # Replace the awkward first 26.8 entry's baseline via the dict. The list
    # above already contains it. Append the rest.
    sensitivities.extend(extra_ev)
    for name, ev_btu in sensitivities:
        baseline = named_baselines.get(name, ice_btu)
        lines.append(
            f"  {name:<62} {btu_to_mj(ev_btu):>8.2f} {percent_less(ev_btu, baseline):>9.1f}%"
        )
    lines.append("")
    lines.append("One-at-a-time sensitivity, on-site diesel path, versus derived gasoline ICE")
    diesel_cases = [
        ("Central, EIA 2024 petroleum ICE heat rate", model.diesel, 1.0, OIL_PRODUCTION_EFF),
        ("Small high-speed diesel, EPA about 30% HHV", DIESEL_EFF_SMALL, 1.0, OIL_PRODUCTION_EFF),
        ("Large slow-speed diesel, EPA 42% HHV", DIESEL_EFF_LARGE_LOW, 1.0, OIL_PRODUCTION_EFF),
        ("Large slow-speed diesel, EPA 48% HHV", DIESEL_EFF_LARGE_HIGH, 1.0, OIL_PRODUCTION_EFF),
        ("Central genset feeding the grid, 5% delivery loss", model.diesel, model.delivery, OIL_PRODUCTION_EFF),
        (
            "Central genset, gasoline well-to-tank factor instead of DOE oil factor",
            model.diesel,
            1.0,
            wtt,
        ),
    ]
    lines.append(f"  {'Case':<72} {'MJ/mi':>8} {'Vs ICE':>10}")
    for name, plant, delivery, upstream in diesel_cases:
        ev_btu = primary_btu_per_mile_ev(model.bev_kwh_per_mile, plant, delivery, upstream)
        lines.append(
            f"  {name:<72} {btu_to_mj(ev_btu):>8.2f} {percent_less(ev_btu, ice_btu):>9.1f}%"
        )
    lines.append("")
    lines.append("Coal path, versus derived gasoline ICE. Central coal is the tested steam heat rate.")
    lines.append(f"  {'Case':<72} {'MJ/mi':>8} {'Vs ICE':>10}")
    for name, heat_rate in (
        ("Coal, 2024 tested steam heat rate", HEAT_RATE_COAL_STEAM_2024),
        ("Coal, 2024 operating heat rate", HEAT_RATE_COAL_OPERATING_2024),
    ):
        ev_btu = primary_btu_per_mile_ev(
            model.bev_kwh_per_mile,
            heat_rate_efficiency(heat_rate),
            model.delivery,
            COAL_PRODUCTION_EFF,
        )
        lines.append(
            f"  {name:<72} {btu_to_mj(ev_btu):>8.2f} {percent_less(ev_btu, ice_btu):>9.1f}%"
        )
    lines.append("")
    lines.append("One-at-a-time sensitivity, chain, primary MJ per MJ at the wheels")
    chain_cases: list[tuple[str, float, float]] = []

    def add_chain(name: str, ev_stages: list[tuple[str, float]], gas_stages: list[tuple[str, float]]) -> None:
        chain_cases.append(
            (
                name,
                primary_per_delivered(ev_stages),
                primary_per_delivered(gas_stages),
            )
        )

    add_chain("Central midpoints", model.ev_stages(model.ccgt, NG_PRODUCTION_EFF), model.gasoline_stages())
    add_chain(
        "Gasoline tank-to-wheel at 12%",
        model.ev_stages(model.ccgt, NG_PRODUCTION_EFF),
        model.gasoline_stages(GASOLINE_TTW_LOW),
    )
    add_chain(
        "Gasoline tank-to-wheel at 30%",
        model.ev_stages(model.ccgt, NG_PRODUCTION_EFF),
        model.gasoline_stages(GASOLINE_TTW_HIGH),
    )
    add_chain(
        "Charging at 84%",
        model.ev_stages(model.ccgt, NG_PRODUCTION_EFF, charge=CHARGE_EFF_LOW),
        model.gasoline_stages(),
    )
    add_chain(
        "Charging at 93%",
        model.ev_stages(model.ccgt, NG_PRODUCTION_EFF, charge=CHARGE_EFF_HIGH),
        model.gasoline_stages(),
    )
    add_chain(
        "EV stored-to-wheels at 87%",
        model.ev_stages(model.ccgt, NG_PRODUCTION_EFF, stored=EV_STORED_EFF_LOW),
        model.gasoline_stages(),
    )
    add_chain(
        "EV stored-to-wheels at 91%",
        model.ev_stages(model.ccgt, NG_PRODUCTION_EFF, stored=EV_STORED_EFF_HIGH),
        model.gasoline_stages(),
    )
    add_chain(
        "CCGT at 7,000 Btu/kWh",
        model.ev_stages(heat_rate_efficiency(HEAT_RATE_CCGT_NEWEST_THRESHOLD), NG_PRODUCTION_EFF),
        model.gasoline_stages(),
    )
    add_chain(
        "CCGT at 7,604 Btu/kWh",
        model.ev_stages(heat_rate_efficiency(HEAT_RATE_CCGT_NG_2020), NG_PRODUCTION_EFF),
        model.gasoline_stages(),
    )
    low_ev = ev_chain(
        NG_PRODUCTION_EFF,
        heat_rate_efficiency(HEAT_RATE_CCGT_NG_2020),
        model.delivery,
        CHARGE_EFF_LOW,
        EV_STORED_EFF_LOW,
    )
    high_ev = ev_chain(
        NG_PRODUCTION_EFF,
        heat_rate_efficiency(HEAT_RATE_CCGT_NEWEST_THRESHOLD),
        GREET_TRANSMISSION_EFF,
        CHARGE_EFF_HIGH,
        EV_STORED_EFF_HIGH,
    )
    add_chain(
        "Illustrative low-advantage bound (bounds pushed together)",
        low_ev,
        model.gasoline_stages(GASOLINE_TTW_HIGH),
    )
    add_chain(
        "Illustrative high-advantage bound (bounds pushed together)",
        high_ev,
        model.gasoline_stages(GASOLINE_TTW_LOW),
    )
    lines.append(f"  {'Case':<62} {'EV MJ':>8} {'Gas MJ':>8} {'EV vs gas':>10}")
    for name, ev_mj, gas_mj in chain_cases:
        lines.append(
            f"  {name:<62} {ev_mj:>8.2f} {gas_mj:>8.2f} {percent_less(ev_mj, gas_mj):>9.1f}%"
        )
    lines.append("")
    lines.append("What would have to be true for a ratio near 8")
    lines.append(
        f"  Stored-energy top (91%) divided by gasoline bottom (12%): "
        f"{EV_STORED_EFF_HIGH / GASOLINE_TTW_LOW:.2f}x. "
        f"Charging is not in this ratio."
    )
    lines.append(
        f"  If grid-to-wheels were exactly 77% over a 12% gasoline car: "
        f"{0.77 / GASOLINE_TTW_LOW:.2f}x. DOE states the grid-to-wheels figure as over 77%."
    )
    lines.append(
        f"  Central grid-to-wheels ({fmt_pct(grid_to_wheels, 1)}) divided by central "
        f"gasoline tank-to-wheel ({fmt_pct(model.ttw, 1)}): "
        f"{grid_to_wheels / model.ttw:.2f}x."
    )
    lines.append(
        f"  Gasoline tank-to-wheel that would make the 91% stored-energy figure an 8x "
        f"ratio: {EV_STORED_EFF_HIGH / 8:.1%}, which is below DOE's 12% floor."
    )
    best_vs_worst_tank = (GGE_KWH / LABEL_GAS_MPG_LOW) / (GGE_KWH / LABEL_EV_MPGE_HIGH)
    lines.append(
        f"  Label corners, tank energy versus wall electricity, {LABEL_EV_MPGE_HIGH} MPGe "
        f"versus {LABEL_GAS_MPG_LOW} mpg: {best_vs_worst_tank:.2f}x. "
        f"Worst EV versus best gasoline label ({LABEL_EV_MPGE_LOW} MPGe versus "
        f"{LABEL_GAS_MPG_HIGH} mpg): "
        f"{(GGE_KWH / LABEL_GAS_MPG_HIGH) / (GGE_KWH / LABEL_EV_MPGE_LOW):.2f}x."
    )
    low_from_mi = LABEL_EV_MI_PER_KWH_LOW * GGE_KWH
    high_from_mi = LABEL_EV_MI_PER_KWH_HIGH * GGE_KWH
    lines.append(
        f"  DOE also gives the model-year 2024 EV span as {LABEL_EV_MI_PER_KWH_LOW:.2f} to "
        f"{LABEL_EV_MI_PER_KWH_HIGH:.2f} mi/kWh on the combined cycle. "
        f"Times 33.705 kWh per gallon-equivalent, that is {low_from_mi:.1f} to "
        f"{high_from_mi:.1f} MPGe. The high end agrees with the stated "
        f"{LABEL_EV_MPGE_HIGH:.0f} MPGe. The low end does not equal the stated "
        f"{LABEL_EV_MPGE_LOW:.0f} MPGe, which is {LABEL_EV_MPGE_LOW / GGE_KWH:.2f} mi/kWh. "
        f"Both spans are kept as DOE published them. The corner cases use the MPGe span."
    )
    lines.append("")
    carnot_typical = carnot_efficiency(TURBINE_GAS_F_TYPICAL, AMBIENT_SINK_F)
    carnot_advanced = carnot_efficiency(TURBINE_GAS_F_ADVANCED, AMBIENT_SINK_F)
    mit = MIT_BRAYTON_EXAMPLE + MIT_RANKINE_EXAMPLE * (1.0 - MIT_BRAYTON_EXAMPLE)
    lines.append("Carnot illustration and the combined-cycle identity")
    lines.append(
        f"  Turbine gas at {TURBINE_GAS_F_TYPICAL:.0f} F ({fahrenheit_to_kelvin(TURBINE_GAS_F_TYPICAL):.1f} K) "
        f"and a {AMBIENT_SINK_F:.0f} F sink ({fahrenheit_to_kelvin(AMBIENT_SINK_F):.2f} K, "
        f"an assumed ambient temperature): Carnot efficiency {fmt_pct(carnot_typical, 1)}."
    )
    lines.append(
        f"  Advanced turbine gas at {TURBINE_GAS_F_ADVANCED:.0f} F against the same sink: "
        f"{fmt_pct(carnot_advanced, 1)}."
    )
    lines.append(
        f"  The 2024 combined-cycle fleet tested efficiency, {fmt_pct(model.ccgt, 2)}, "
        f"is far below either Carnot figure. The sink temperature is assumed, not measured."
    )
    lines.append(
        f"  MIT illustration: Brayton {MIT_BRAYTON_EXAMPLE:.0%} plus Rankine "
        f"{MIT_RANKINE_EXAMPLE:.0%} on the heat the Brayton cycle rejects = {mit:.0%}."
    )
    lines.append("")
    lines.append("Headlines")
    for sentence in headline_sentences(model):
        lines.append(f"  {sentence}")
    lines.append("")
    lines.append(f"Chart written to {FIGURE_PATH.relative_to(ROOT)}")
    lines.append(FOOTER)
    return "\n".join(lines) + "\n"


def _wrap(draw, text: str, font, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _font(size: int, bold: bool = False):
    from PIL import ImageFont

    names = (
        [
            "/usr/share/fonts/truetype/macos/Inter-SemiBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/macos/Inter-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for path in names:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def write_chart(model: Central, path: Path) -> None:
    from PIL import Image, ImageDraw

    specs = [
        ("Gasoline ICE", model.gasoline_stages()),
        ("EV, combined-\ncycle gas", model.ev_stages(model.ccgt, NG_PRODUCTION_EFF)),
        (
            "EV, diesel\ngenerators",
            model.ev_stages(model.diesel, OIL_PRODUCTION_EFF, delivery=1.0),
        ),
        ("EV, simple-\ncycle gas", model.ev_stages(model.simple_cycle, NG_PRODUCTION_EFF)),
        ("EV, coal", model.ev_stages(model.coal, COAL_PRODUCTION_EFF)),
    ]
    # Draw order is bottom to top.
    order = ["vehicle", "charging", "delivery", "plant", "upstream"]
    colors = {
        "wheels": (15, 123, 76),
        "vehicle": (217, 119, 6),
        "charging": (109, 40, 217),
        "delivery": (37, 99, 235),
        "plant": (185, 28, 28),
        "upstream": (87, 83, 78),
    }
    legend = [
        ("wheels", "Delivered to the wheels"),
        ("vehicle", "Lost in the vehicle"),
        ("charging", "Lost charging the battery"),
        ("delivery", "Lost delivering electricity"),
        ("plant", "Lost in the power plant"),
        ("upstream", "Lost producing and moving fuel"),
    ]

    width, height = 1440, 1040
    image = Image.new("RGB", (width, height), (255, 252, 247))
    draw = ImageDraw.Draw(image)
    title_font = _font(34, bold=True)
    sub_font = _font(18)
    label_font = _font(16)
    small_font = _font(14)
    tiny_font = _font(13)

    draw.text((64, 36), "Where 100 units of primary energy go", font=title_font, fill=(28, 25, 23))
    draw.text(
        (64, 84),
        "Central case. Each bar starts at 100 units of fuel energy and ends at energy that reaches the wheels.",
        font=sub_font,
        fill=(68, 64, 60),
    )

    plot_left, plot_right = 110, 1040
    plot_top, plot_bottom = 170, 700
    plot_h = plot_bottom - plot_top
    draw.rectangle((plot_left, plot_top, plot_right, plot_bottom), fill=(255, 255, 255))

    for tick in (0, 25, 50, 75, 100):
        y = plot_bottom - round(tick / 100 * plot_h)
        draw.line((plot_left, y, plot_right, y), fill=(231, 229, 228), width=1)
        label = str(tick)
        bbox = draw.textbbox((0, 0), label, font=small_font)
        draw.text((plot_left - 16 - (bbox[2] - bbox[0]), y - 8), label, font=small_font, fill=(68, 64, 60))

    draw.text((24, plot_top - 28), "Share of primary energy", font=small_font, fill=(68, 64, 60))

    slot = (plot_right - plot_left) / len(specs)
    bar_w = 118
    for index, (name, stages) in enumerate(specs):
        losses, delivered = stage_balance(stages)
        loss_map = dict(losses)
        fractions = [("wheels", delivered)] + [(key, loss_map[key]) for key in order]
        center = plot_left + slot * index + slot / 2
        x0 = center - bar_w / 2
        x1 = center + bar_w / 2
        acc = 0.0
        edges = [0]
        for _key, fraction in fractions:
            acc += fraction
            edges.append(round(acc * plot_h))
        for (key, fraction), bottom_edge, top_edge in zip(fractions, edges, edges[1:]):
            if top_edge <= bottom_edge:
                continue
            y_top = plot_bottom - top_edge
            y_bottom = plot_bottom - bottom_edge
            draw.rectangle((x0, y_top, x1, y_bottom), fill=colors[key])
            if fraction >= 0.07:
                text = f"{fraction * 100:.0f}%"
                bbox = draw.textbbox((0, 0), text, font=small_font)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                tx = center - tw / 2
                ty = (y_top + y_bottom) / 2 - th / 2 - 2
                draw.text((tx, ty), text, font=small_font, fill=(255, 255, 255))
        for line_index, line in enumerate(name.split("\n")):
            bbox = draw.textbbox((0, 0), line, font=label_font)
            tw = bbox[2] - bbox[0]
            draw.text(
                (center - tw / 2, plot_bottom + 18 + line_index * 22),
                line,
                font=label_font,
                fill=(28, 25, 23),
            )

    legend_x = 1100
    legend_y = 190
    draw.text((legend_x, legend_y), "Reading the bars", font=_font(18, bold=True), fill=(28, 25, 23))
    for offset, (key, label) in enumerate(legend):
        y = legend_y + 44 + offset * 42
        draw.rectangle((legend_x, y, legend_x + 22, y + 22), fill=colors[key])
        draw.text((legend_x + 34, y + 2), label, font=label_font, fill=(28, 25, 23))

    notes = [
        (
            "Gasoline has no power plant, grid, or charger, so those slices are empty and the engine "
            "loss sits in the vehicle. Diesel generators are on site, so grid loss is zero."
        ),
        (
            "EV vehicle loss is what remains after regenerative braking. Slices under 7% are left "
            "unlabeled. Percents on the bars are rounded, so a bar can add to 99 or 101."
        ),
        (
            "Inputs: EIA heat rates, DOE/GREET upstream factors, and DOE and fueleconomy.gov "
            "vehicle ranges. Midpoints are marked in the script."
        ),
    ]
    note_y = 780
    for note in notes:
        for line in _wrap(draw, note, tiny_font, 1320):
            draw.text((64, note_y), line, font=tiny_font, fill=(68, 64, 60))
            note_y += 22
        note_y += 6
    draw.text((64, note_y + 12), AUTHOR, font=small_font, fill=(28, 25, 23))
    draw.text((64, note_y + 40), FOOTER, font=tiny_font, fill=(87, 83, 78))

    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, format="PNG")


def self_check(model: Central) -> None:
    wtt = gasoline_wtt()
    if round(wtt * 100, 2) != 81.36:
        raise AssertionError(f"gasoline well-to-tank rounded to {wtt * 100:.4f}, expected 81.36")

    greet_ng = NG_PRODUCTION_EFF * GREET_NG_GENERATION_EFF * GREET_TRANSMISSION_EFF
    greet_coal = COAL_PRODUCTION_EFF * GREET_COAL_GENERATION_EFF * GREET_TRANSMISSION_EFF
    greet_oil = OIL_PRODUCTION_EFF * GREET_OIL_GENERATION_EFF * GREET_TRANSMISSION_EFF
    for value, expected, name in (
        (greet_ng, 41.35, "natural gas"),
        (greet_coal, 32.18, "coal"),
        (greet_oil, 26.85, "oil"),
    ):
        if round(value * 100, 2) != expected:
            raise AssertionError(f"GREET {name} product {value * 100:.4f} != {expected}")

    if abs(model.ccgt - BTU_PER_KWH / HEAT_RATE_CCGT_NG_2024) > 1e-15:
        raise AssertionError("combined-cycle efficiency drifted from the heat rate")

    for stages in (
        model.gasoline_stages(),
        model.ev_stages(model.ccgt, NG_PRODUCTION_EFF),
        model.ev_stages(model.diesel, OIL_PRODUCTION_EFF, delivery=1.0),
    ):
        losses, delivered = stage_balance(stages)
        total = delivered + sum(loss for _name, loss in losses)
        if abs(total - 1.0) > 1e-12:
            raise AssertionError(f"stage balance {total}")

    # The one-way motor band must not be a factor in the central EV chain.
    _losses, delivered = stage_balance(model.ev_stages(model.ccgt, NG_PRODUCTION_EFF))
    expected = (
        NG_PRODUCTION_EFF * model.ccgt * model.delivery * model.charge * model.stored
    )
    if abs(delivered - expected) > 1e-12:
        raise AssertionError("EV chain does not match the five central factors")

    ice = primary_btu_per_mile_gasoline(model.ice_mpg)
    ev = primary_btu_per_mile_ev(model.bev_kwh_per_mile, model.ccgt, model.delivery, NG_PRODUCTION_EFF)
    if not ev < ice:
        raise AssertionError("central combined-cycle EV should use less primary energy per mile")

    # Fleet primary-energy ratio is not 8.
    if ice / ev > 4:
        raise AssertionError("fleet primary ratio exceeded the range this check expects")

    if not FIGURE_PATH.is_file() or FIGURE_PATH.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        raise AssertionError("chart PNG was not written")

    joule_ratio = BEV_REALWORLD_MPGE / model.ice_mpg
    if not 3.5 < joule_ratio < 4.5:
        raise AssertionError(f"unexpected fleet joule ratio {joule_ratio}")
    high_from_mi = LABEL_EV_MI_PER_KWH_HIGH * GGE_KWH
    if abs(high_from_mi - 140.5) > 0.2:
        raise AssertionError(f"mi/kWh to MPGe conversion looks inverted: {high_from_mi}")
    stated_low_mi_per_kwh = LABEL_EV_MPGE_LOW / GGE_KWH
    if abs(stated_low_mi_per_kwh - 1.57) > 0.02:
        raise AssertionError(f"53 MPGe should be about 1.57 mi/kWh, got {stated_low_mi_per_kwh}")


def check_readme(sentences: list[str]) -> None:
    if not README_PATH.is_file():
        raise SystemExit(f"Missing {README_PATH}")
    text = README_PATH.read_text(encoding="utf-8")
    missing = [sentence for sentence in sentences if sentence not in text]
    if missing:
        joined = "\n".join(missing)
        raise SystemExit(f"README is missing {len(missing)} headline sentence(s):\n{joined}")
    for required in (AUTHOR, FOOTER):
        if required not in text:
            raise SystemExit(f"README is missing branding: {required}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-doc",
        action="store_true",
        help="Exit with an error if README.md does not contain the headline sentences.",
    )
    args = parser.parse_args(argv)
    model = Central()
    write_chart(model, FIGURE_PATH)
    report = format_report(model)
    sys.stdout.write(report)
    self_check(model)
    if args.check_doc:
        check_readme(headline_sentences(model))


if __name__ == "__main__":
    main()

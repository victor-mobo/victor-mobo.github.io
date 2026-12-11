---
title: "Move, Hide or Pay? Owner Responses to Flight-Data Aircraft Tax Enforcement in Los Angeles County"
short_title: "Move, Hide or Pay?"
status: work-in-progress
type: Research proposal
year: 2026
date: 2026-12-11          # first posted
updated: 2026-12-11
jel: [H26, H71, H24, K34, L93]
keywords:
  - tax enforcement
  - property tax
  - aircraft property tax
  - wealth taxation
  - mobile assets
  - tax avoidance
  - tax evasion
  - third-party information
  - ADS-B flight-tracking data
  - FAA privacy programs
  - Los Angeles County Assessor
  - bunching
  - notches
  - tax-induced migration
abstract: >-
  In January 2026 the Los Angeles County Assessor began using ADS-B flight-tracking
  data to find aircraft that are habitually located in the county but missing from the
  property-tax roll, including visiting aircraft. The program became public on
  16 March 2026. An owner facing the new enforcement can pay, cut the nights the aircraft
  spends in the county, move its base to another county or state, or hide its identity
  behind the Federal Aviation Administration's privacy programs. This project measures
  what share of owners takes each route and how much of the county's gross recurring
  revenue survives. Because flight data record where an aircraft physically sleeps and
  registration records show where it is registered, the project can separate real from
  paper relocation of the same taxable asset.
faq:
  - q: "Does Los Angeles County use flight-tracking (ADS-B) data to assess aircraft property tax?"
    a: >-
      Yes. The Los Angeles County Assessor began using ADS-B position data to identify
      aircraft habitually located in the county but not on the property-tax roll in
      January 2026, and announced the program on 16 March 2026. The county's release
      says aircraft are taxable based on where they are primarily located and operated.
  - q: "Is there a fixed number of nights after which a visiting aircraft is taxed in Los Angeles County?"
    a: >-
      Not in written law or guidance. Trade-press reports describe an investigation
      trigger of about 20 nights in the county, but California's situs rules (Property
      Tax Rule 205 and the Board of Equalization's Assessors' Handbook 577) set no night
      or day count. Rule 205 places situs at the airport where an aircraft is habitually
      situated when not in flight. The counting window behind the reported trigger is
      not public.
  - q: "How can aircraft owners respond to flight-data tax enforcement?"
    a: >-
      Four ways: pay (including appealing the assessment), cut the nights the aircraft
      spends in the county below the investigation trigger, move the aircraft's base to
      another county or state, or reduce its visibility through the FAA's Privacy ICAO
      Address program. This project measures the share of owners taking each route.
  - q: "Has anyone studied how aircraft owners respond to property-tax enforcement?"
    a: >-
      Strumpf (Tax Flights, 2023) shows that aircraft are flown out of taxing states
      around the annual assessment date, using flight records for 2004–09. That is a
      response to a known tax calendar. To my knowledge no study measures responses to a
      tax authority's new use of third-party location data for a mobile asset, which is
      the question of this project.
  - q: "Why does moving an aircraft to another California county not always reduce its tax?"
    a: >-
      California property-tax rates are close to 1% of assessed value in every county,
      so a move within the state lowers expected tax only by lowering the chance of being
      found. A move pays when the relocation cost is below the reduction in detection
      probability times the tax bill. If the destination county also uses flight
      tracking, the gain is close to zero.
---

## The question

Property taxes on aircraft, boats and other movable assets are hard to enforce: the asset can leave, and the authority often does not know it was there. Since January 2026 the Los Angeles County Assessor has used ADS-B broadcasts, the position signals that most aircraft in US controlled airspace are required to transmit, to find aircraft that are habitually located in the county but missing from the roll, including aircraft based elsewhere that spend many nights in the county. The program became public on 16 March 2026.

Owners now face four options:

1. **Pay**, with or without an appeal.
2. **Trim** the aircraft's nights in Los Angeles County below the reported investigation trigger.
3. **Move** the aircraft's base to another California county or out of state.
4. **Hide** the aircraft's identity, for example through the FAA's Privacy ICAO Address (PIA) program, which lets an aircraft broadcast a temporary address not linked to its public registration.

The project asks what share of affected owners takes each route, and how much of the county's gross recurring revenue survives once they do. The general question behind it is how much of a tax on movable wealth survives when the tax authority acquires location data.

## Setting

- **Situs rules.** California taxes aircraft as personal property at the airport where they are "habitually situated when not in flight" (Property Tax Rule 205, 18 CCR 205). An aircraft with "mere transitory contact" with California has no situs in the state (Board of Equalization, *Assessors' Handbook* 577). For an aircraft with situs in more than one state, the California share is apportioned by days in the state over 365 (BOE annotation 740.0003). None of these sources sets a minimum number of nights or days.
- **The reported trigger.** Trade-press coverage since March 2026 describes an investigation trigger of about 20 nights in the county for visiting aircraft. It is an assessment practice rather than a legal rule, and its counting window (calendar year, the twelve months before the 1 January lien date, or a rolling window) and its unit (county or airport) are not public.
- **Timing.** The program started in January 2026 and was announced on 16 March 2026. The 1 January 2026 lien date therefore precedes any behavioural response, and 1 January 2027 is the first lien date owners could respond to.
- **Spread and pushback.** Other Southern California counties have been reported to assess short-stay visiting aircraft, and a provision of the federal ALERT Act (§105) that would bar tax use of ADS-B data passed the House of Representatives in April 2026. Its fate in the final bill is unresolved. A federal ban would be a second shock to the same population.

## A simple model of the owner's choice

Let an aircraft have assessed value $V$ and annual tax $T = \tau V$, with $\tau$ close to 1% in every California county.

**Moving within California.** Because the rate is roughly the same everywhere, a move from Los Angeles (detection probability $p_1$) to county $c$ (detection probability $p_c$) changes expected tax only through detection. With a one-off relocation cost $R$, the owner moves if

$$R < (p_1 - p_c)\,\tau V.$$

Two predictions follow. First, if the destination tracks too ($p_c \approx p_1$), the gain is close to zero, so after March 2026 outflows from Los Angeles should go disproportionately to counties that do not track. Second, the condition holds for $V > V^* = R / \big((p_1 - p_c)\tau\big)$, so for a fixed relocation cost the response rate rises with aircraft value, and revenue-weighted responses are larger than headcount responses.

**Trimming nights.** At the investigation trigger the owner's expected cost jumps by

$$\Delta = pL + c,$$

where $p$ is the probability of investigation, $c$ the cost of being investigated (advisers, appeals) and $L$ the liability once investigated. For an aircraft with situs in another state, $L$ is the apportioned share $T d/365$ at $d = 20$ nights, about \$600 for a \$1m aircraft and about \$12,000 for a \$20m jet at a 1.1% rate. The notch is therefore small for most visitors and large only at the top of the value distribution. Because the owner must show taxable situs elsewhere to obtain apportionment, $L$ is larger for owners whose home state does not tax aircraft as property.

**Hiding.** A privacy address removes the link between broadcast and registration. Hiding and moving are substitutes: both lower $p$, so the share of owners who move understates the response if hiding is cheap.

Across parameter values that no existing data pin down, the share of gross recurring revenue the county keeps ranges from under 2% to about 28%. The model cannot settle the answer; it has to be measured.

## Approach

The project follows aircraft rather than owners' tax filings: it links flight-tracking data to aircraft registration and assessment records and asks where each aircraft goes, physically and on paper, after the program became known. Flight data show where an aircraft sleeps; the registry and the tax roll show where it is registered and assessed. The gap between the two, for the same asset, is an outcome in its own right. Migration responses to taxation are well measured in administrative data (Kleven, Landais and Saez 2013; Kleven, Landais, Saez and Schultz 2014), but administrative data record paper residence. Here physical use and legal residence are observed separately.

## Related literature

- **Strumpf (2023), *Tax Flights*.** Aircraft are flown out of taxing states around the assessment date (2004–09 flight records). The closest paper; it studies gaming of a known calendar, not responses to new enforcement information.
- **Johannesen, Langetieg, Reck, Risch and Slemrod (2020), *Taxing Hidden Wealth*, AEJ: Economic Policy**, and **Bethmann and Kvasnicka (2026), *Journal of Comparative Economics*.** Disclosure responses to offshore enforcement and purchased bank data for financial wealth. No spatial relocation margin and no legal concealment route.
- **Langenmayr and Zyska (2023), *Journal of Public Economics*.** Evaders buy a new identifier, citizenship by investment, to escape information exchange. The FAA privacy address is the aviation analogue.
- **Almunia and Lopez-Rodriguez (2018), *Under the Radar*, AEJ: Economic Policy.** Firms bunch below an enforcement threshold.
- **Kleven (2016), *Bunching*, Annual Review of Economics**, and **Best and Kleven (2018), *Review of Economic Studies*.** Estimating behavioural responses to notches.
- **Slemrod (2025), *Tax Privacy*, Journal of Economic Perspectives**, and **Slemrod and Vergara (2026), *International Tax and Public Finance*.** The trade-off between privacy and enforcement that this project's estimates would price.
- **Michel and Strohmeier, *Flying in Private Mode*.** How much the Privacy ICAO Address program actually hides.

## Status

Work in progress (December 2026). Data work is under way; there are no results yet. Comments are welcome.

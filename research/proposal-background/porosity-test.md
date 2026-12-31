# Measuring porosity and pore size on every run

*Status: proposed by Claude, 2026-12-31. Calculated, not tested, and not accepted. Written for the pore-structure work in [issue 122](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/issues/122) and [PR 123](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/pull/123). Code: [`models/porosity-oil-test.py`](models/porosity-oil-test.py) and [`models/twin-gas-model.py`](models/twin-gas-model.py).*

Weigh every forest for porosity, and let a plain twin from the same run take up oil from a needle for pore size. The patterned sample stays dry and simple, and the twin is used up.

![Every run makes a patterned sample and a plain twin; the twin takes up oil from a needle; uptake speed gives pore size and the plateau gives porosity](figures/porosity-oil-test.png)

## What the test has to respect

These come from Rob Davis:

- Many samples are needed, so each one stays simple, with no test features on it.
- Porosity is wanted for every sample.
- A dispenser brings a drop into contact, filmed from the side as in a contact angle goniometer. A camera above would not help, because the forest is too black to show the wet front.
- The liquid should not evaporate.
- A twin may be tested in place of the sample.

## The two pieces

Every run makes two 7 × 15 mm pieces side by side, split along the gas flow: the sample, and a plain twin on blanket alumina. The forest covers 6 × 13 mm of each, and that is the area to use. The 15.6 mm pocket needs a 1 mm rib between them.

The two do not see quite the same gas, because a plain forest uses more. Beside a grid with 25 µm openings, the gas that feeds growth is under 1% scarcer above the twin if that gas is ethylene, and 10 to 22% scarcer if it is a trace product such as butadiene. The twin costs the sample about 3% at most. Swapping sides doesn't cancel this.

## Porosity, on both pieces

Take the dry weight before the iron, after growth and after filling, plus height and area. The expected error between samples is 0.6 percentage points on plain forests and 1.5 with 4 µm walls. Weigh in dry gas, because in room air a bare forest can hold more than its own weight in water ([Stein 2014](https://doi.org/10.1021/nn5002408), abstract only).

## Pore size, on the twin

1. Fill the forest with carbon first, for 4 minutes or more. A bare forest collapses when wetted, and forests filled for 2 or 3 minutes broke up or cracked in water ([Laughlin 2022](https://scholarsarchive.byu.edu/etd/9579)).
2. Bring a needle of hexadecane into contact and keep it in the drop. A side camera and the pump hold the wet spot 1 mm wide, so the pump supplies only what the forest takes.
3. The speed of uptake gives the pore size to about 4%. The total, about 6 µL in 11 to 15 minutes, gives porosity to about 2 points.

| Point | Detail |
| --- | --- |
| Which pore size | The gap between tubes, or the mean 4V/S, which is 3 to 5 times larger. State which. Transport equations need the mean |
| Why not let the drop go | A released drop spreads and soaks in at once, so its volume says almost nothing about pore size |
| Why not on the pattern | The openings hold about 15 times more oil than the walls |
| Weight against oil | Gives the carbon's density or the sealed-off void, not both. Get the density first, from light fillings with nothing sealed |
| Liquid | Hexadecane melts at 18 °C, so hold the station at 25 °C. Squalane works but takes about 2 hours |
| Afterward | An oiled twin never goes back into the furnace or the sputter chamber |

**What it measures.** The test reads the forest after filling, so it covers growth and filling together. Weighing the bare forest first separates the two for porosity, but not for pore size.

## Still open

- **A check against cross-section SEM** on about a dozen filled pieces. It is hard to do well, so it should not be planned as a routine step.
- **Wetting.** The calculation assumes that hexadecane wets the carbon fully. One drop on a flat, carbon-coated chip would show it.
- **Handling.** How the robot lifts one half at a time onto the balance.
- **Where filling happens.** Filling in the growth tube would allow weighing partway and topping up, but leftover carbon may change the next growth. Nobody has tested that.
- **The spread of pore sizes.** Weight and oil give averages only.

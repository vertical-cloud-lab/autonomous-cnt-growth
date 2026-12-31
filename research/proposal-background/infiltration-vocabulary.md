# Porous infiltration: concepts and vocabulary

*Status: Claude's digest of one book, 2026-12-31, not yet reviewed by a person. Definitions are paraphrased; page numbers are the printed ones. The book is copyrighted and is not in this repository.*

Whether a forest fills evenly depends on one ratio, the Thiele modulus: how fast the gas reacts on the tubes compared with how fast it diffuses in. That is the central idea of Angel Yanguas-Gil's [Growth and Transport in Nanostructured Materials](https://doi.org/10.1007/978-3-319-24672-7) (Springer, 2017), and it gives the proposal a standard vocabulary for infiltration. The book covers gases only, so chromatography in liquids needs a second source.

## The ideas that matter most

1. **Even filling is a race between reaction and diffusion.** The Thiele modulus is small when gas reaches the bottom before it reacts, and the coating is then even. When it is large, the top fills first and seals (pp. 75-77).
2. **Molecules that rarely stick go deeper.** If a molecule reacts on one collision in 10,000, it explores the whole forest first. In a round pore, the highest sticking probability that still coats evenly falls as the square of the aspect ratio (pp. 72-73, 77).
3. **Shape matters more than size, until the gas gets dense.** When molecules hit walls more often than each other, a small pore and a large one with the same aspect ratio coat alike (pp. 46-47, 78). At atmospheric pressure this breaks down for pores near 1 µm (p. 6).
4. **A growth rate that ignores pressure coats evenly.** Gas is always scarcer deep inside. If the rate barely depends on pressure, that scarcity does no harm (pp. 80-84).
5. **An added gas can even out the coating.** A species that blocks reaction sites lowers the sticking probability, at the cost of speed (pp. 88-90). Adding hydrogen slows silicon growth from silane in this way (p. 89).
6. **Pores change as they fill, and some get cut off.** In a bundle of fibers, growing coatings touch and leave voids that gas can no longer reach (pp. 101, 119).
7. **A porous sample starves its surroundings.** It can take up gas about ten times faster than its bare surface chemistry suggests, which affects whatever sits beside it (pp. 91, 120-124).

## Vocabulary

### Pore structure

| Term | Meaning | In a forest | Page |
| --- | --- | --- | --- |
| Total porosity | Share of the volume that is empty | What weight and size give | 11 |
| Effective porosity (ε) | Share that is empty and that gas can reach | Lower than total once voids seal | 11 |
| Pore size distribution | How much volume sits in pores of each size | Set by uneven tube spacing, then by filling | 11 |
| Micropore, mesopore, macropore | 0.3-2 nm, 2-50 nm, over 50 nm | Gaps start as macropores and can fill down to mesopores | 11 |
| Specific surface area (s̄) | Wall area per unit volume. Some fields use area per mass | Rises as the coated tubes thicken, until they touch | 8 |
| Surface area enhancement (sₑ) | Wall area per unit of wafer area; equals s̄ × height | Very large for a tall forest | 8 |
| Mean pore size (d = 4V/S) | Four times pore volume over wall area, treating pores as equal cylinders | Not the same as the gap between tubes (see below) | 59 |
| Aspect ratio | Depth over width | Height over pore size, or over opening width for a pattern | 9 |
| Tortuosity (τ) | How much a winding path slows diffusion | Differs along and across the tubes | 59-60 |
| Deterministic or random substrate | A designed geometry or a disordered one | The pattern is designed; the gaps between tubes are random | 8, 11 |

### Gas transport

| Term | Meaning | In a forest | Page |
| --- | --- | --- | --- |
| Mean free path (λ) | Average distance between collisions of gas molecules | About 0.2 to 0.3 µm at 900 °C and atmospheric pressure (calculated) | 6 |
| Knudsen number (Kn = λ/d) | Above 1, wall collisions dominate | Above 1 in the gaps of a filled forest; far below 1 in a 25 µm opening | 6 |
| Knudsen diffusion | Diffusion by bouncing between walls; faster in wider pores | Governs small gaps | 57-59 |
| Molecular diffusion | Diffusion by gas molecules hitting each other; slower at higher pressure | Governs the patterned openings | 61, 79 |
| Transitional regime, Bosanquet formula | The range between the two, where both resistances add | Bare forests at atmospheric pressure | 61 |
| Transmission probability (W) | Chance that a molecule entering one side leaves by the other | Gives pore size × ε/τ from one flow measurement | 58-61 |
| View factor | Chance that a molecule leaving one spot lands on another | Useful for walls and openings; same math as radiant heat | 42, 45-50 |
| Surface diffusion | Adsorbed molecules moving along the wall | Adds to transport in very small pores | 62 |

### Reaction and filling

| Term | Meaning | In a forest | Page |
| --- | --- | --- | --- |
| Chemical vapor infiltration (CVI) | Chemical vapor deposition used to densify a porous preform, often fibers | The standard name for carbon filling | 14-15 |
| Sticking or reaction probability (β) | Chance that one wall collision ends in reaction | Must be tiny for a tall forest | 5 |
| Thiele modulus (h\_T) | Compares reaction rate with diffusion rate | The number that predicts even or top-heavy filling | 15, 75 |
| Effectiveness factor (η) | Actual reaction rate over the rate with no diffusion limit | Share of the forest's surface doing useful work | 15-16 |
| Conformality, step coverage | How even a coating is; thickness at the bottom over thickness at the top | Carbon on the tubes at the base over carbon at the top | 3-4 |
| Transport-limited, reaction-limited | Which step sets the speed: gas supply or surface chemistry | Reaction-limited filling is the even kind | 27, 83 |
| Precursor depletion | Loss of reactive gas with depth | Also happens along the furnace tube | 80 |
| Conformal zone | The pressures and temperatures that coat a given structure evenly | What the AI would map for each forest | 82-85 |
| Growth inhibition | Adding a species that lowers β | A possible extra setting for filling | 88-90 |
| Superconformal | Coats faster at the bottom than at the top | Would avoid a sealed top | 85-88 |
| Pinch-off, pore constriction | The entrance closes before the inside is full | The closed top that spoils a black coating | 72-73, 101, 119-120 |
| Self-limited growth, atomic layer deposition (ALD) | Each gas pulse stops when reaction sites run out | The route to even oxide coatings | 30-32 |
| Saturation front | The depth a short ALD pulse has coated, with a sharp edge | Its depth reveals how easily gas moves | 92-95 |

### Pore size and gap are different numbers

Take 120 tubes per µm², evenly spaced. The table shows why the proposal must say which number it reports.

| Forest | Gap between tubes | Mean pore size, 4V/S |
| --- | --- | --- |
| Bare, 11 nm tubes | 87 nm | 950 nm |
| Lightly filled, 44 nm tubes | 54 nm | 200 nm |

The gap is the narrowest space between neighbors. The mean pore size counts all the open space, and it is the one that belongs in the book's equations. These are Claude's calculations. The tube count and the bare diameter are the ones assumed in [Kane 2018](https://scholarsarchive.byu.edu/etd/7124).

## Ways to measure pores that follow from the book

The book models pores and has no chapter on measuring them. Four measurements still follow from its ideas, and the first needs nothing beyond what is already proposed.

| Measurement | What it gives | What it needs | Limits |
| --- | --- | --- | --- |
| Compare porosity from weight with porosity from oil uptake | Total minus effective porosity, which is the sealed-off void | The weighing and oil test already proposed | The carbon's density must be known first, from light fillings with nothing sealed; at 18% solid, a 10% error in it looks like about 2 percentage points of void |
| Compare coating thickness at the top and base of a broken piece | Step coverage, and from it the Thiele modulus | Cross-section SEM | Not an easy check: judging infiltration uniformity by SEM is hard in practice. Uses up a piece; assumes one reacting gas |
| Give a short ALD pulse and find how deep it coated | How easily gas diffuses in, if the wall area is known | An ALD tool, then SEM with composition analysis | Uses up a piece; sensitive to the assumed number of reaction sites |
| Measure gas flow through the forest | Pore size × ε/τ in one number | A forest open at both ends | Forests on a wafer are closed at the base |

BYU has already done the third. Kane 2018 found a diffusivity of 0.3 cm²/s, give or take 75%, for trimethylaluminum in a 1.3 mm forest. The repository's [infiltration model](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/simulation/infiltration/README.md) notes that this rests on an assumed site density 17 times below the one Kane counted, so the true value could be much higher.

All four give averages. None gives the pore size distribution.

## What it means for the lead questions

- **Run-to-run spread (question 1).** Where a few samples can be sectioned, report step coverage beside porosity and pore size. Two forests can hold the same carbon and still differ from top to bottom.
- **Iron, growth and filling together (question 2).** Height, tube count, tube diameter and filling recipe all meet in the Thiele modulus. That makes it a natural quantity for the AI to predict and test.
- **Pattern and filling (question 3).** How evenly patterned walls fill, and how that changes with infiltration temperature, is an open experimental question. The hypothesis to test is that patterned walls fill more uniformly, and more so at higher infiltration temperature. Until that is measured, a plain twin's pores shouldn't be assumed to match the wall's.
- **An even-filling target needs a number.** The book calls a coating even when the Thiele modulus is below 1. By its own formula, a value of 1 still leaves the base with only 65% of the top's thickness. Reaching 90% needs 0.47, and 99% needs 0.14.

The repository's model already uses the Thiele modulus. It finds that ethylene alone would fill a 300 µm forest almost evenly, with a starting value of 0.03 to 0.04. It blames the closed top on a second, faster-reacting species formed in the hot gas, which no measurement has confirmed. In the book's terms, that species has a much higher sticking probability.

## Chromatography and optics

**Chromatography.** The book mentions it once, on p. 65: molecules that adsorb and let go travel more slowly through a porous material. Its equation divides the diffusivity by 1 plus the ratio of adsorbed to gas-phase molecules (p. 66). That ratio plays the part of the retention factor in chromatography, though the book doesn't make the link.

Porosity, tortuosity, specific surface area and pore size distribution carry over to liquids. Knudsen number, mean free path and Knudsen diffusion don't, because molecules in a liquid are always in contact.

The proposal will also need terms that the book lacks:

- retention factor
- plate height and the van Deemter equation
- band broadening
- permeability
- capillary flow, which drives the thin-layer plates BYU has made

**Optics.** View factors come from radiant heat transfer, so the same math describes light bouncing between matte walls (pp. 42, 45). A deep opening traps light the way it traps reactive molecules: many collisions, each with some chance of absorption. This carry-over is Claude's inference. It holds only where the openings are much wider than the wavelength, so it fits patterned walls and not the gaps between tubes.

## Equations to correct before using

Five printed equations look wrong. Check the original papers before any of them goes into a calculation.

| Equation | Page | Problem |
| --- | --- | --- |
| 1.4, mean free path | 6 | Pressure is missing from the denominator |
| 2.31 and 4.87, ALD dose time | 34, 96 | The diffusion term is twice what the book's own model gives when solved numerically, and twice its Eq. 4.84 for deep pores |
| 3.62, Knudsen diffusivity | 59 | Uses 1/4 where Eqs. 3.54 and 4.23 use 1/3 |
| 4.47, even-coating condition | 83 | The inequality points the wrong way; compare Eq. 4.42 |
| 5.65, mean molecular speed | 120 | The fraction is upside down; compare Eq. 3.55 |

Tortuosity also has two conventions. Some authors write τ² where this book writes τ (p. 60), so a quoted value needs its definition.

## Sources

Claude read the whole book. Page numbers are the printed ones, and the definitions are paraphrased. Forest numbers marked as calculated are Claude's and haven't been measured.

- Yanguas-Gil, [Growth and Transport in Nanostructured Materials](https://doi.org/10.1007/978-3-319-24672-7), Springer, 2017
- Kane 2018, [BYU thesis](https://scholarsarchive.byu.edu/etd/7124), as recorded in the repository; the thesis itself wasn't reread
- Repository, [carbon infiltration model](https://github.com/vertical-cloud-lab/autonomous-cnt-growth/blob/72e24a1/simulation/infiltration/README.md)

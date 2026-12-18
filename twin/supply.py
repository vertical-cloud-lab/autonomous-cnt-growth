"""Supply for the CNT twin: what the lab stocks, what it costs on a given day, how long it takes to arrive, when to
reorder it, and when to buy a station used.

    python -m twin.supply                 # the stocked items, their reorder points and the used-equipment verdicts
    python -m twin.supply used            # writes twin/econ_out/used_trade.csv and .md

Port of byu-vcl ``vertical-lab/twin/supply.py`` (``Item``, ``Market``, ``Stores``) and of the used-equipment
trade-off in ``round6c.py`` (``TRADE``, ``P_DUD``, ``RECOVERY``) to CNT growth. What changed and why is in
``twin/PORTING.md``. In short:

* **Prices come from ``twin/prices.csv``**, one row per price with the page it was read from and the time read
  (UTC), never from constants in this file. ``load_prices()`` reads it; ``price()`` returns a value, its range and
  its row. Rows whose ``source_url`` starts with ``bom:`` are part prices copied from ``bom/bom.csv`` or
  ``tools/bom-consumables.csv``; ``check_bom_rows()`` fails if a copy no longer matches its BOM line.
* **Items are what a CNT growth lab stocks**: gas cylinders (H2, C2H4, Ar, He, 1 % O2 in Ar), wafers, catalyst
  sources, quartz carriers and preheat tubes, indenter punches, filters, gaskets and O-rings, lab supplies. Each has
  a driver (what uses it up: standard liters of a gas, a run, a tested forest, a coupon, a year), a pack size, a
  lognormal lead time and a supplier kind.
* **The market** keeps byu-vcl's daily log-price process only where a CNT lab is exposed to a commodity: helium
  (USGS Grade-A helium prices; the 2022 shortage). Everything else drifts with services and consumables. Lead times
  carry BYU's purchasing step (``OFFICE_*``, assumed as in byu-vcl).
* **Reorder points** (the twin standard's heuristic, round 6c's rule): reorder when stock on hand plus on order falls
  to the 99th percentile of the whole lead time (purchasing office and a failed first channel included) times 1.5
  times the mean daily use, and order enough to cover ``cover_days``. ``simulate_stock()`` replays a horizon day by
  day with seeded lead times to check the rule never runs the lab out.
* **Used equipment** (the twin standard): buy used when ``s / 0.20 + w d / 15 >= 2`` and ``d >= -30``, where ``s`` is
  the expected saving as a share of the new price (a dud's loss and the new unit bought after it included) and ``d``
  the expected days sooner; the line passes through Sterling's three examples (20 % cheaper and 15 days sooner; the
  same price and 30 days sooner; 40 % cheaper on the same day). Candidates come from ``sourcing/used-candidates.csv``.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRICES = HERE / "prices.csv"
OUT = HERE / "econ_out"
YEAR = 365.0
L_PER_FT3 = 28.3168


# ------------------------------------------------------------------------------------------------------- prices
@dataclass(frozen=True)
class Price:
    key: str
    item: str
    category: str
    subcategory: str
    value: float
    unit: str
    low: float
    high: float
    source_url: str
    read_utc: str
    estimate: bool
    note: str


def _num(x, default=None):
    try:
        return float(str(x).replace(",", "").replace("$", "").strip())
    except (TypeError, ValueError):
        return default


def load_prices(path: Path = PRICES) -> dict:
    """``twin/prices.csv`` -> {key: Price}. A blank low or high takes the value."""
    out = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            if not r.get("key") or r["key"].startswith("#"):
                continue
            v = _num(r["value"])
            if v is None:
                continue
            lo, hi = _num(r.get("value_low"), v), _num(r.get("value_high"), v)
            out[r["key"]] = Price(r["key"], r["item"], r["category"], r["subcategory"], v, r["unit"], min(lo, v),
                                  max(hi, v), r["source_url"], r["read_utc"],
                                  str(r["estimate"]).strip().lower() in ("yes", "y", "true", "1"), r.get("note", ""))
    return out


_P: dict | None = None


def prices(reload: bool = False) -> dict:
    global _P
    if _P is None or reload:
        _P = load_prices()
    return _P


def price(key: str, which: str = "value") -> float:
    """A price by key: ``which`` is 'value', 'low' or 'high'."""
    p = prices()[key]
    return {"value": p.value, "low": p.low, "high": p.high}[which]


def bom_rows() -> dict:
    """Every line of bom/bom.csv and tools/bom-consumables.csv by id."""
    rows = {}
    for p in (ROOT / "bom" / "bom.csv", ROOT / "tools" / "bom-consumables.csv"):
        if p.exists():
            with open(p, newline="") as fh:
                for r in csv.DictReader(fh):
                    rows[r["id"]] = r
    return rows


def check_bom_rows(path: Path = PRICES) -> list:
    """Rows copied from a BOM (``source_url`` 'bom:<id>' or 'bom:<id>/<divisor>') that no longer match it. A divisor
    turns a pack price into a unit price (a pack of 10 gaskets: 'bom:MC1/10')."""
    bad, B = [], bom_rows()
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            src = r.get("source_url", "")
            if not src.startswith("bom:"):
                continue
            ref = src[4:]
            bid, div = (ref.split("/", 1) + ["1"])[:2]
            b = B.get(bid)
            if b is None:
                bad.append((r["key"], f"BOM id {bid} not found"))
                continue
            lo, hi = _num(b["unit_low_usd"]), _num(b["unit_high_usd"])
            d = float(div)
            want_lo, want_hi = lo / d, hi / d
            got_lo, got_hi = _num(r["value_low"], _num(r["value"])), _num(r["value_high"], _num(r["value"]))
            if abs(got_lo - want_lo) > 0.01 + 1e-6 * want_lo or abs(got_hi - want_hi) > 0.01 + 1e-6 * want_hi:
                bad.append((r["key"], f"prices.csv {got_lo}-{got_hi} but BOM {bid} gives {want_lo:.2f}-{want_hi:.2f}"))
    return bad


# ------------------------------------------------------------------------------------------------------- items
@dataclass
class Item:
    key: str
    name: str
    unit: str                      # what one order unit is: a cylinder, a wafer, a pack
    price_key: str                 # row of twin/prices.csv giving the price of one unit
    subcategory: str               # consumables subcategory in twin/econ.py
    driver: str                    # what uses it up: 'gas:<name>', 'run', 'tested', 'coupon', 'wafer', 'year', ...
    per: float                     # units used per driver unit (cylinders per standard liter, tips per run, ...)
    lead_days: float = 5.0         # median days from the order leaving BYU purchasing to the item on the shelf
    lead_gsd: float = 1.5          # geometric standard deviation of that lead
    lead_src: str = "assumed"
    pack: float = 1.0              # units per order line
    commodity: str | None = None   # 'helium': prices follow the helium index
    passthrough: float = 0.0       # share of a commodity move that reaches this item's price (log-elasticity)
    p_fail: float = 0.0            # chance the first channel fails (backorder, discontinued, wrong item)
    fail_days: float = 21.0
    hazmat: bool = False           # compressed gas: delivered by the gas supplier's truck on its route
    connected: int = 0             # cylinders on the manifold at once (in use, not stock)
    office: bool = True            # goes through BYU purchasing (False: a standing account, e.g. gas cylinders)
    set_size: int = 0              # used as a full set at a scheduled task (filters, KF rings): keep one set on hand
    note: str = ""


def usable_liters(content_ft3: float, usable_frac: float = 0.95) -> float:
    return content_ft3 * L_PER_FT3 * usable_frac


# Cylinder contents (standard ft3 per full cylinder) and usable shares: the operations model's choices
# (operations/data/params.yaml, safety option B), plus helium and the O2 mix at a size 300 and a size 200.
CYL = {
    "H2": dict(content_ft3=60.0, usable=0.95, connected=1, src="operations/data/params.yaml: small (size 80 class) "
               "60 ft3 H2 cylinder, safety option B"),
    "C2H4": dict(content_ft3=108.0, usable=0.90, connected=1, src="operations/data/params.yaml: a quarter of a "
                 "size 300, 108 ft3"),
    "Ar": dict(content_ft3=336.0, usable=0.95, connected=2, src="operations/data/params.yaml: size 300, 336 ft3, two "
               "in parallel"),
    "He": dict(content_ft3=291.0, usable=0.95, connected=1, src="assumed: size 300 UHP helium, about 291 ft3 (the "
               "common catalog content of a 300 cylinder at 2,640 psig)"),
    "O2Ar": dict(content_ft3=150.0, usable=0.90, connected=1, src="assumed: a size 200 certified mix, about 150 ft3"),
}


CYL_OF = {"cyl_h2": "H2", "cyl_c2h4": "C2H4", "cyl_ar": "Ar", "cyl_he": "He", "cyl_o2ar": "O2Ar"}


def cylinder_liters(gas: str) -> float:
    c = CYL[gas]
    return usable_liters(c["content_ft3"], c["usable"])


def catalogue() -> list:
    """The stocked items. Prices are keys into twin/prices.csv; lead times are typical (sources in each line)."""
    I = Item
    gas_lead = ("BYU Chemistry Stores delivers cylinders on its route (assumed 1-3 days); a standing account, so no "
                "purchasing step")
    items = [
        I("cyl_h2", "Hydrogen, UHP, small cylinder (60 ft3)", "cylinder", "gas_h2_cyl", "gas", "gas:H2",
          1.0 / cylinder_liters("H2"), 2.0, 1.6, gas_lead, hazmat=True, connected=CYL["H2"]["connected"], office=False),
        I("cyl_c2h4", "Ethylene, quarter-size cylinder (108 ft3)", "cylinder", "gas_c2h4_cyl", "gas", "gas:C2H4",
          1.0 / cylinder_liters("C2H4"), 3.0, 1.8, gas_lead + "; ethylene is not always on the truck (assumed)",
          hazmat=True, connected=CYL["C2H4"]["connected"], office=False),
        I("cyl_ar", "Argon, UHP, size 300", "cylinder", "gas_ar_cyl", "gas", "gas:Ar", 1.0 / cylinder_liters("Ar"),
          2.0, 1.5, gas_lead, hazmat=True, connected=CYL["Ar"]["connected"], office=False),
        I("cyl_he", "Helium, UHP, size 300", "cylinder", "gas_he_cyl", "gas", "gas:He", 1.0 / cylinder_liters("He"),
          3.0, 2.0, gas_lead + "; allocation in a shortage (2022) stretched it (assumed)", commodity="helium",
          passthrough=0.6, p_fail=0.05, fail_days=14.0, hazmat=True, connected=CYL["He"]["connected"], office=False),
        I("cyl_o2ar", "1 % O2 in Ar, certified mix (size 200)", "cylinder", "gas_o2ar_cyl", "gas", "gas:O2Ar",
          1.0 / cylinder_liters("O2Ar"), 14.0, 1.6, "assumed: certified mixes are blended to order, about 2 weeks",
          hazmat=True, connected=CYL["O2Ar"]["connected"], office=False),
        I("wafer_oxide", "Si wafer, 100 mm, prime, 100 nm thermal oxide", "wafer", "wafer_100_oxide",
          "substrates_bought", "wafer_oxide", 1.0, 7.0, 1.6, "assumed: in stock at the wafer vendor, parcel",
          pack=25.0),
        I("wafer_bare", "Si wafer, 100 mm, prime, bare", "wafer", "wafer_100_bare", "substrates_bought", "wafer_bare",
          1.0, 7.0, 1.6, "assumed: in stock at the wafer vendor, parcel", pack=25.0),
        I("fe_source", "Iron pellets, 99.95 %, 100 g (BOM SB26)", "bottle", "evap_fe_charge", "catalyst_sources",
          "evap_batch", 1.0 / 1000.0, 7.0, 1.6, "assumed: Lesker stock item",
          note="a bottle refills the 7 cc pocket for about 1,000 batches of 0.5-5 nm (assumed)"),
        I("al2o3_source", "Aluminum oxide, 99.99 %, sapphire pieces (BOM SB27)", "bottle", "evap_al2o3_charge",
          "catalyst_sources", "evap_batch", 1.0 / 500.0, 7.0, 1.6, "assumed: Lesker stock item",
          note="about 500 batches of 5-20 nm a bottle (assumed)"),
        I("liner_fe", "Crucible liners, FABMATE graphite, 7 cc, set of 2 (BOM SB24)", "set", "evap_liner_fe",
          "catalyst_sources", "evap_batch", 1.0 / 200.0, 7.0, 1.6, "assumed: Lesker stock item",
          note="about 100 heat cycles a liner (assumed)"),
        I("liner_al2o3", "Crucible liners, tungsten, 7 cc, set of 2 (BOM SB25)", "set", "evap_liner_al2o3",
          "catalyst_sources", "evap_batch", 1.0 / 400.0, 7.0, 1.6, "assumed: Lesker stock item",
          note="about 200 heat cycles a liner (assumed)"),
        I("qcm_crystal", "QCM crystal, 6 MHz, gold (BOM SB31, packs of 10)", "each", "qcm_crystal", "catalyst_sources",
          "evap_batch", 1.0 / 100.0, 10.0, 1.6, "assumed: Inficon-compatible stock item", pack=10.0,
          note="about 1 um of mostly Al2O3 a crystal, 100 batches at about 10 nm (assumed)"),
        I("quartz_carrier", "Quartz sample carrier (BOM R8)", "each", "quartz_carrier", "quartz", "carrier_wear",
          1.0, 21.0, 1.6, "assumed: a glass shop makes them to order"),
        I("preheat_tube", "Fused quartz preheat tube, 25 mm OD (BOM G2)", "each", "quartz_preheat_tube", "quartz",
          "tube_swap", 1.0 / 10.0, 28.0, 1.5, "BOM G2: 14-42 days (estimate)",
          note="the swapped tube is baked and reused; one in ten swaps retires a tube (assumed)"),
        I("indenter_tip", "Flat punch, tungsten carbide, cut and lapped (BOM M13)", "each", "indenter_tip",
          "indenter_tips", "tested", 1.0 / 2500.0, 5.0, 1.5, "assumed: rod from stock, lapped in house",
          note="two a year at the operations model's 5,700 tests (operations K12)"),
        I("filter_inline", "Inline gas filter, 7 um (tools MC10, Swagelok SS-4FW-7)", "each", "filter_inline",
          "filters", "year", 5.0, 10.0, 1.6, "assumed", set_size=5, note="the set of five once a year (MT-03)"),
        I("cf_gasket", "Copper gasket, 4.5 in. CF (tools MC1, pack of 10)", "pack", "cf_gasket_450_pack",
          "orings_gaskets", "cf_open", 1.0 / 10.0, 5.0, 1.5, "assumed: Lesker stock item"),
        I("cf_gasket_275", "Copper gasket, 2.75 in. CF annealed (tools MC3, pack of 5)", "pack", "cf_gasket_275_pack",
          "orings_gaskets", "window_open", 1.0 / 5.0, 5.0, 1.5, "assumed: Lesker stock item"),
        I("kf_ring", "KF40 centering ring with FKM O-ring (tools MC4)", "each", "kf40_ring", "orings_gaskets", "year",
          18.0, 5.0, 1.5, "assumed: Lesker stock item", set_size=18, note="the full set once a year (MT-02)"),
        I("lab_supplies", "Gloves, wipes, IPA, archive boxes (per forest)", "forest", "lab_supplies_per_forest",
          "lab_supplies", "forest", 1.0, 3.0, 1.5, "assumed"),
    ]
    return items


ITEMS = {i.key: i for i in catalogue()}


# ------------------------------------------------------------------------------------------------------- market
@dataclass
class Scenario:
    key: str
    note: str
    service_drift: float = 0.03       # per year on everything without a commodity
    vol: dict = field(default_factory=dict)          # commodity -> annual log volatility
    shock_rate: dict = field(default_factory=dict)   # commodity -> shocks per year
    shock_size: dict = field(default_factory=dict)   # commodity -> (mean, sd) of the log jump
    half_life_days: float = 365.0


# Helium: Grade-A helium averaged about $250-450 per Mcf in 2021-2025 with a jump in 2022-2023 (USGS MCS; the
# number in twin/prices.csv row usgs_he_* when read). Volatility and the shock are scenario inputs, stated here.
SCENARIOS = {
    "calm": Scenario("calm", "prices flat, no shocks, quoted lead times", service_drift=0.0),
    "historical": Scenario("historical", "3 %/yr drift on services and consumables; helium at 15 %/yr log volatility "
                           "with a 2022-type shortage about once a decade (+48 %, USGS Grade-A helium $210 to $310 "
                           "per Mcf from 2021 to 2022, decaying over a year)",
                           vol={"helium": 0.15}, shock_rate={"helium": 0.1}, shock_size={"helium": (0.39, 0.1)}),
    "helium_shortage": Scenario("helium_shortage", "historical, plus a shortage in the first year: helium +86 % (USGS "
                                "Grade-A $210 to $390 per Mcf from 2021 to 2023) decaying over 18 months, allocation "
                                "(a 25 % chance an order fails first time)",
                                vol={"helium": 0.15}, shock_rate={"helium": 0.1},
                                shock_size={"helium": (0.62, 0.05)}, half_life_days=540.0),
    "inflation": Scenario("inflation", "6 %/yr on services and consumables, helium as historical",
                          service_drift=0.06, vol={"helium": 0.15}, shock_rate={"helium": 0.1},
                          shock_size={"helium": (0.39, 0.1)}),
}


class Market:
    """Daily price indices (1.0 on day 0) and lead-time draws over a horizon, drawn up front from the scenario and
    the seed, so the two arms of one seed face the same market (byu-vcl's design)."""

    # BYU's purchasing step before a vendor sees the order: median days, spread, the chance an order lapses and
    # sits (byu-vcl's OFFICE_* for DAL's orders; assumed to carry over to BYU Physics).
    OFFICE_MEDIAN_DAYS, OFFICE_GSD, OFFICE_LAPSE_P, OFFICE_LAPSE_DAYS = 3.0, 2.5, 0.08, 30.0

    def __init__(self, scenario: str | Scenario = "historical", seed: int = 0, days: int = int(10 * YEAR) + 1):
        self.sc = SCENARIOS[scenario] if isinstance(scenario, str) else scenario
        self.days = days
        self.seed = seed
        rng = np.random.default_rng(30_000 + seed)
        self.rng = np.random.default_rng(40_000 + seed)
        t = np.arange(days + 1)
        self.log_index = {}
        self.events = []
        for c, s in self.sc.vol.items():
            dW = rng.normal(0.0, s / math.sqrt(YEAR), days)
            x = np.concatenate([[0.0], np.cumsum(-0.5 * s * s / YEAR + dW)])
            n = rng.poisson(self.sc.shock_rate.get(c, 0.0) * days / YEAR)
            starts = sorted(rng.uniform(0, days, n))
            if self.sc.key == "helium_shortage":
                starts = [30.0] + starts
            for d0 in starts:
                m, sd = self.sc.shock_size.get(c, (0.3, 0.1))
                size = rng.normal(m, sd)
                prof = np.where(t >= d0, np.exp(-np.maximum(t - d0, 0) * math.log(2) / self.sc.half_life_days), 0.0)
                x = x + size * prof
                self.events.append(dict(day=float(d0), commodity=c, log_size=float(size)))
            self.log_index[c] = x

    def index(self, commodity: str | None, day: float) -> float:
        if not commodity or commodity not in self.log_index:
            return 1.0
        d = int(min(max(day, 0), self.days))
        return float(math.exp(self.log_index[commodity][d]))

    def drift(self, day: float) -> float:
        return (1.0 + self.sc.service_drift) ** (max(day, 0.0) / YEAR)

    def price(self, item: Item, day: float, which: str = "value") -> float:
        base = price(item.price_key, which)
        return base * self.index(item.commodity, day) ** item.passthrough * self.drift(day)

    def office_delay(self) -> float:
        d = self.OFFICE_MEDIAN_DAYS * math.exp(self.rng.normal(0.0, math.log(self.OFFICE_GSD)))
        if self.rng.random() < self.OFFICE_LAPSE_P:
            d += self.OFFICE_LAPSE_DAYS
        return d

    def lead_time(self, item: Item, day: float) -> tuple:
        """Days from the order to the shelf (office included), and whether the first channel failed."""
        lt = item.lead_days * math.exp(self.rng.normal(0.0, math.log(item.lead_gsd)))
        lt += self.office_delay() if item.office else 0.0
        p = item.p_fail
        if item.commodity and self.sc.key == "helium_shortage" and day < 18 * 30:
            p = max(p, 0.25)
        failed = self.rng.random() < p
        if failed:
            lt += item.fail_days * math.exp(self.rng.normal(0.0, 0.4))
        return lt, failed


# ------------------------------------------------------------------------------------------------------- reorder
def lead_quantile(item: Item, q: float = 0.99, n: int = 20_000, seed: int = 0) -> float:
    """The q-quantile of the whole lead (office, vendor, a failed first channel) by Monte Carlo, seeded."""
    rng = np.random.default_rng(50_000 + seed)
    vend = item.lead_days * np.exp(rng.normal(0.0, math.log(item.lead_gsd), n))
    off = Market.OFFICE_MEDIAN_DAYS * np.exp(rng.normal(0.0, math.log(Market.OFFICE_GSD), n))
    off = off + np.where(rng.random(n) < Market.OFFICE_LAPSE_P, Market.OFFICE_LAPSE_DAYS, 0.0)
    if not item.office:
        off = np.zeros(n)
    fail = np.where(rng.random(n) < item.p_fail, item.fail_days * np.exp(rng.normal(0.0, 0.4, n)), 0.0)
    return float(np.quantile(vend + off + fail, q))


@dataclass
class StockRule:
    item: str
    daily_use: float           # units a day (mean)
    lead_q99_days: float
    rop: float                 # reorder when on hand + on order <= rop
    order_qty: float           # units per order (whole packs)
    opening: float             # stock on the shelf at t = 0
    orders_per_year: float
    note: str = ""


def reorder_rule(item: Item, daily_use: float, peak: float = 1.5, q: float = 0.99, cover_days: float = 30.0,
                 seed: int = 0, work_frac: float = 1.0) -> StockRule:
    """Round 6c's rule: the reorder point covers the q-quantile of the whole lead at ``peak`` times the daily use on
    working days (the mean over ``work_frac``, the share of days the lab works), and, for items used a few whole
    units at a time, the Poisson q-quantile of the use over that lead; each order covers ``cover_days`` of
    mean use, in whole packs, at least one pack. Cylinders on the manifold (``connected``) are in use, not stock,
    and are added on top. An item used as a full set at a scheduled task keeps a set on hand above that."""
    L = lead_quantile(item, q, seed=seed)
    u = daily_use / max(work_frac, 1e-9)
    base = math.ceil(peak * u * L - 1e-9)
    if item.subcategory != "gas":     # few, whole units: also cover the Poisson q-quantile of use over the lead
        from scipy.stats import poisson
        base = max(base, int(poisson.ppf(q, u * L)))
    rop = base + item.connected + item.set_size
    raw = max(daily_use * cover_days, item.set_size, 1e-9)
    packs = max(1, math.ceil(raw / item.pack - 1e-9))
    qty = packs * item.pack
    opening = rop + qty
    opy = daily_use * YEAR / qty if qty > 0 else 0.0
    return StockRule(item.key, daily_use, L, float(rop), float(qty), float(opening), opy,
                     note=f"ROP = ceil({peak} x {u:.4g}/working day x {L:.1f} d) + {item.connected} on the manifold"
                          f" + a set of {item.set_size}")


def simulate_stock(rules: dict, daily_use: dict, days: int, market: Market, arm: str = "") -> dict:
    """Replay ``days`` with the reorder rules: each day uses its demand (a float array per item, units a day),
    orders whole order quantities when on hand plus on order falls to the reorder point, and records orders, money,
    and days short. Returns {item: dict(...)}."""
    out = {}
    for k, rule in rules.items():
        it = ITEMS[k]
        use = np.asarray(daily_use[k], float)
        on_hand = rule.opening
        pipeline = []   # (arrival day, qty)
        short_days, short_units, spend, orders, waits = 0, 0.0, 0.0, 0, []
        for d in range(days):
            arrived = [q for (a, q) in pipeline if a <= d]
            pipeline = [(a, q) for (a, q) in pipeline if a > d]
            on_hand += sum(arrived)
            need = use[d] if d < len(use) else 0.0
            if need > on_hand + 1e-12:
                short_days += 1
                short_units += need - on_hand
                on_hand = 0.0
            else:
                on_hand -= need
            pos = on_hand + sum(q for _, q in pipeline)
            if pos <= rule.rop + 1e-12:
                lt, failed = market.lead_time(it, d)
                pipeline.append((d + lt, rule.order_qty))
                spend += rule.order_qty * market.price(it, d)
                orders += 1
                waits.append(lt)
        out[k] = dict(arm=arm, orders=orders, spend=spend, short_days=short_days, short_units=short_units,
                      mean_lead=float(np.mean(waits)) if waits else 0.0, end_on_hand=on_hand)
    return out


# ------------------------------------------------------------------------------------------------------- used
TRADE = dict(s_ref=0.20, d_ref=15.0, score=2.0, max_late_d=30.0,
             source="Sterling on byu-vcl PR 427 (2026-12-05): 'at least 20 % cheaper and at least 15 days sooner; or "
                    "about the same price but much sooner; or much cheaper with about the same lead time'; 'much' read "
                    "as twice the first example (30 days, 40 %); the 30-day cap on lateness is byu-vcl's "
                    "(round6c.py TRADE), ported unchanged")
# The chance a used unit can't be made to work as the lab needs it, by the listing's condition, and what the lab
# gets back from such a dud (byu-vcl round6c.py P_DUD and RECOVERY, assumed there and unchanged here).
P_DUD = {"refurbished_warranty": 0.02, "warranty": 0.03, "refurbished": 0.05, "new_surplus": 0.03, "tested": 0.06,
         "used": 0.10, "as_is_tested": 0.12, "as_is": 0.20}
RECOVERY = {"refurbished_warranty": 0.9, "warranty": 0.8, "refurbished": 0.5, "new_surplus": 0.5, "tested": 0.5,
            "used": 0.3, "as_is_tested": 0.2, "as_is": 0.1}


def trade_score(s: float, d: float, w: float = 1.0) -> float:
    """``s`` the expected saving's share of the new price, ``d`` the expected days sooner, ``w`` a day's weight."""
    return s / TRADE["s_ref"] + w * d / TRADE["d_ref"]


def trade_ok(s: float, d: float, w: float = 1.0) -> bool:
    return trade_score(s, d, w) >= TRADE["score"] - 1e-9 and d >= -TRADE["max_late_d"]


def condition_class(text: str) -> str:
    """Map a listing's condition words to a P_DUD class."""
    t = (text or "").lower()
    if "refurb" in t and ("warrant" in t or "certified" in t):
        return "refurbished_warranty"
    if "certified pre-owned" in t or "warrant" in t:
        return "warranty"
    if "refurb" in t or "rebuilt" in t:
        return "refurbished"
    if "new" in t and ("surplus" in t or "open box" in t or "sealed" in t or "unused" in t or "never used" in t):
        return "new_surplus"
    if "as is" in t or "as-is" in t or "untested" in t:
        return "as_is_tested" if "tested" in t and "untested" not in t else "as_is"
    if "tested" in t or "working" in t:
        return "tested"
    return "used"


def _days(text: str) -> float | None:
    """The middle of the first 'a-b' (or single) number of days in a lead-time cell; None when the cell gives none
    (an auction's closing date, 'not stated', 'unknown')."""
    import re
    t = (text or "").lower()
    if not t or "auction" in t or "closed" in t or "sold" in t:
        return None
    if "+" in t:      # '3-7 (in stock) + 10-15 recalibration': the parts add
        parts = [_days(x) for x in t.split("+")]
        return sum(x for x in parts if x is not None) if parts[0] is not None else None
    m = re.search(r"(?<![\d-])(\d{1,3})\s*-\s*(\d{1,3})(?![\d-])", t)
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2
    m = re.search(r"(?<![\d-])(\d{1,3})(?![\d-])", t)
    if m and ("day" in t or t.strip().isdigit()):
        return float(m.group(1))
    if "in stock" in t or "ships" in t:
        return 5.0
    return None


def used_verdicts(path: Path = ROOT / "sourcing" / "used-candidates.csv", w: float = 1.0) -> list:
    """Each BOM line's best used candidate (rank 1 marked 'consider' or 'check-first'), judged by the trade-off.

    Expected saving s: new price (BOM midpoint) less the used total (price, shipping, adders), less a dud's expected
    loss (P_DUD x (1 - RECOVERY) x the used total, plus the new unit bought after it, which saves nothing), over the
    new price. Expected days sooner d: the new lead's midpoint less the used one's (5 days if the listing says in
    stock and nothing else), less the dud's expected delay (P_DUD x the new lead). ``w`` weights the days (1: the
    station binds, as the cell does; byu-vcl gave idle stations a tenth)."""
    rows = list(csv.DictReader(open(path, newline="")))
    bq = {b["id"]: b for b in csv.DictReader(open(ROOT / "bom" / "bom.csv", newline=""))}
    best = {}
    for r in rows:
        if r["rank"].strip() != "1" or r["recommend"].strip() not in ("consider", "check-first"):
            continue
        best.setdefault(r["bom_id"], r)
    out = []
    for bid, r in best.items():
        used = _num(r["used_total_usd"]) or _num(r["price_usd"])
        lo, hi = _num(r["new_low_usd"]), _num(r["new_high_usd"])
        if used is None or lo is None or hi is None:
            out.append(dict(bom_id=bid, item=r["bom_item"], verdict="not judged (no price)", s=None, d=None,
                            score=None, cond="", used_usd=used, new_mid_usd=None, url=r["url"], read_utc=r["read_utc"]))
            continue
        new = (lo + hi) / 2
        cond = condition_class(r["condition"])
        pd, rec = P_DUD[cond], RECOVERY[cond]
        dn = _days(r["lead_time_new_days"])
        du = _days(r["lead_time_used_days"])
        if dn is None:
            dn = 30.0
        if du is None:
            du = dn
        # a dud: the lab loses (1 - recovery) of the used price and then buys new (no saving on that branch)
        s = ((1 - pd) * (new - used) - pd * (1 - rec) * used) / new
        d = (1 - pd) * (dn - du) - pd * (du + 14.0)   # a dud is found at checkout (2 weeks) and the new lead restarts
        sc = trade_score(s, d, w)
        ok = trade_ok(s, d, w)
        q = _num(bq.get(bid, {}).get("qty", "")) or 0.0
        out.append(dict(bom_id=bid, item=r["bom_item"], cond=cond, used_usd=round(used, 2), new_mid_usd=round(new, 2),
                        lead_new_d=dn, lead_used_d=du, s=round(s, 3), d=round(d, 1), score=round(sc, 2),
                        verdict="buy used (check first)" if ok else "buy new", bom_qty=q,
                        in_baseline="yes" if q > 0 else "no (an option; qty 0 in bom/bom.csv)",
                        expected_saving_usd=round(s * new * max(q, 1.0), 0), url=r["url"], read_utc=r["read_utc"]))
    for o in out:
        o.setdefault("bom_qty", _num(bq.get(o["bom_id"], {}).get("qty", "")) or 0.0)
        o.setdefault("in_baseline", "yes" if o["bom_qty"] > 0 else "no (an option; qty 0 in bom/bom.csv)")
    return out


def write_used(path_csv: Path = OUT / "used_trade.csv") -> list:
    rows = used_verdicts()
    path_csv.parent.mkdir(parents=True, exist_ok=True)
    keys = ["bom_id", "item", "bom_qty", "in_baseline", "cond", "used_usd", "new_mid_usd", "lead_new_d", "lead_used_d",
            "s", "d", "score", "verdict", "expected_saving_usd", "url", "read_utc"]
    with open(path_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return rows


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "used":
        rows = write_used()
        n = sum(1 for r in rows if str(r["verdict"]).startswith("buy used"))
        print(f"{len(rows)} BOM lines with a used candidate; buy used on the trade-off: {n}")
    else:
        for it in ITEMS.values():
            print(f"{it.key:16s} {it.name[:50]:50s} lead q99 {lead_quantile(it):5.1f} d")

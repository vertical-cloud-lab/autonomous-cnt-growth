#!/usr/bin/env python3
"""Vendor-specific reading of a saved page (issue 51): list price at the BOM quantity, price breaks, and the
stock or lead-time text exactly as shown, turned into days. Used by build_audit.py.

Each reader returns a dict with: unit (price per BOM unit at the BOM quantity, after packs), breaks (text),
stock (text as shown), lead (low, high days) and basis (where the lead time came from), or {} when the
page gives nothing usable. Day counts from a weekday name ("Delivers Monday") are counted from the read
date; "In stock" with no ship time is 1 to 7 days (stock plus ground transit).
"""
import math
import re
from datetime import date, timedelta

READ = date(2026, 12, 11)
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
MONEY = r"\$\s?([\d,]+(?:\.\d+)?)"


def m2f(s):
    return float(s.replace(",", ""))


def weekday_days(name):
    name = name.lower()
    if name == "today":
        return 0
    if name == "tomorrow":
        return 1
    if name in DAYS:
        d = (DAYS.index(name) - READ.weekday()) % 7
        return d or 7
    return None


def lead_from_text(t):
    """(low, high) days from a stock or lead-time phrase, or None."""
    s = t.lower()
    m = re.search(r"(\d+)\s*(?:-|to)\s*(\d+)\s*(week|wk|day|business day)", s)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        k = 7 if m.group(3).startswith(("week", "wk")) else (7 / 5 if "business" in m.group(3) else 1)
        return round(a * k), round(b * k)
    m = re.search(r"(\d+)\s*(week|wk|day|business day)", s)
    if m:
        a = int(m.group(1))
        k = 7 if m.group(2).startswith(("week", "wk")) else (7 / 5 if "business" in m.group(2) else 1)
        return round(a * k), round(a * k)
    m = re.search(r"delivers\s+(today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday)", s)
    if m:
        d = weekday_days(m.group(1))
        return d, d
    if re.search(r"in[- ]stock|available\s*today|ready to ship|\d[\d,]*\s+available|ships today|same day", s):
        return 1, 7
    return None


def mcmaster(lines, pn, qty, unit):
    """McMaster: '$14.86 per pack of 100', '$5.94 each', tiers '1-9 / $x / 10 or more / $y', per-cm rails."""
    try:
        i = max(k for k, x in enumerate(lines) if x.upper() == pn.upper() and k + 1 < len(lines)
                and (lines[k + 1].startswith("$") or re.match(r"^\d", lines[k + 1])))
    except ValueError:
        return {}
    blk = lines[i + 1:i + 16]
    stock = next((x for x in blk if re.match(r"^(delivers|ships|this item|not in stock|in stock)", x, re.I)), "")
    out = {"stock": stock}
    lt = lead_from_text(stock) if stock else None
    if lt:
        out["lead"] = lt
    m = re.match(MONEY + r"\s+per\s+pack\s+of\s+([\d,]+)", blk[0], re.I)
    if m:
        price, pack = m2f(m.group(1)), int(m.group(2).replace(",", ""))
        out["breaks"] = f"${price:,.2f} per pack of {pack}"
        out["pack"] = (price, pack)
        return out
    m = re.match(MONEY + r"\s+(each|per [a-z. ]+)$", blk[0], re.I)
    if m:
        out["unit_price"] = m2f(m.group(1))
        out["breaks"] = f"${out['unit_price']:,.2f} {m.group(2)}"
        return out
    tiers = []  # e.g. ['1-59 cm.', '$0.30', '60 or more', '$0.25'] or ['1-9', '$10.27 each', '10 or more', '$9.24 each']
    k = 0
    while k + 1 < len(blk) and re.match(r"^\d[\d,]*(\s*-\s*\d[\d,]*|\s+or more)", blk[k]) and blk[k + 1].startswith("$"):
        tiers.append((blk[k], blk[k + 1]))
        k += 2
    if tiers:
        out["tiers"] = tiers
        out["breaks"] = "; ".join(f"{a}: {b}" for a, b in tiers)
    return out


def tier_price(tiers, n):
    """Price per unit for quantity n from [(range text, '$x ...'), ...]."""
    best = None
    for rng, p in tiers:
        val = m2f(re.search(MONEY, p).group(1))
        nums = [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", rng)]
        lo = nums[0]
        hi = nums[1] if len(nums) > 1 and "or more" not in rng else math.inf
        if lo <= n <= hi:
            best = val
    return best


def lesker(lines, pn, qty, unit):
    out = {}
    for k, x in enumerate(lines):
        if x.startswith("Unit Price") and k + 1 < len(lines):
            m = re.search(MONEY, lines[k + 1])
            if m and "unit_price" not in out:
                out["unit_price"] = m2f(m.group(1))
        if x.startswith("Availability") and k + 1 < len(lines) and "stock" not in out:
            out["stock"] = lines[k + 1]
    if out.get("stock"):
        lt = lead_from_text(out["stock"])
        if lt:
            out["lead"] = lt
    if "unit_price" in out:
        out["breaks"] = f"${out['unit_price']:,.2f} unit price"
    return out


def thorlabs(lines, pn, qty, unit):
    out = {}
    idx = [k for k, x in enumerate(lines) if x.upper() == pn.upper()]
    if not idx:
        return out
    j = idx[-1]
    blk = lines[j:j + 30]
    for k, x in enumerate(blk):
        if x.startswith("$") and "unit_price" not in out:
            out["unit_price"] = m2f(re.search(MONEY, x).group(1))
        if x in ("Available", "Lead Time", "Availability") and k + 1 < len(blk) and "stock" not in out:
            nxt = blk[k + 1]
            # The page shows "Available: Today" for stock, or "Available: Lead Time", a link to an inquiry form
            # whose text the select-all copy drops, so the next line is the "Release Date" label.
            out["stock"] = f"{x} {nxt}" if nxt != "Release Date" else "Available: Lead Time (inquiry form, no date shown)"
    if out.get("stock"):
        lt = lead_from_text(out["stock"].replace("Available Today", "available today"))
        if lt:
            out["lead"] = lt
    if "unit_price" in out:
        out["breaks"] = f"${out['unit_price']:,.2f} each"
    return out


def edmund(html, lines, pn, qty, unit):
    out = {}
    m = re.search(r"Volume Pricing(.{0,400})", " | ".join(lines))
    tiers = re.findall(r"Qty\s+(\d+)(?:-(\d+)|\+)\s*\|\s*\$([\d,]+\.\d\d)", " | ".join(lines))
    if tiers:
        out["breaks"] = "; ".join(f"Qty {a}{'-' + b if b else '+'}: ${c}" for a, b, c in tiers)
        for a, b, c in tiers:
            if int(a) <= qty and (not b or qty <= int(b)):
                out["unit_price"] = m2f(c)
    m = re.search(r'class="instock">([^<]+)<', html)
    if m:
        out["stock"] = " ".join(m.group(1).split())
        n = re.match(r"(\d+)", out["stock"])
        if n and int(n.group(1)) >= max(qty, 1):
            out["lead"] = (1, 7)
    return out


def accuglass(html, lines, pn, qty, unit):
    out = {}
    card = re.search(r'data-test="ProductPageCard"[^>]*stockquantity="(\d+)"[^>]*title="([^"]*)"', html)
    if card:
        out["stock"] = f"page data: stock quantity {card.group(1)} ({card.group(2)})"
        if int(card.group(1)) >= max(qty, 1):
            out["lead"] = (1, 7)
    for k, x in enumerate(lines):
        if x == pn and k + 2 < len(lines):
            for y in lines[k + 1:k + 4]:
                mm = re.search(MONEY, y)
                if mm:
                    out["unit_price"] = m2f(mm.group(1))
                    out["breaks"] = f"${out['unit_price']:,.2f} each"
                    break
            break
    return out


def automationdirect(lines, pn, qty, unit):
    """AutomationDirect: the item block runs from the part-number heading to '<pn> Specifications'."""
    out = {}
    try:
        i = next(k for k, x in enumerate(lines) if x.upper() == pn.upper())
    except StopIteration:
        return out
    end = next((k for k in range(i + 1, len(lines)) if lines[k].endswith("Specifications")), min(len(lines), i + 40))
    blk = lines[i + 1:end]
    for x in blk:
        if re.match(r"^\$[\d,]+\.\d\d$", x) and "unit_price" not in out:
            out["unit_price"] = m2f(x[1:])
        if re.match(r"^(\d[\d,]*\s+available|out of stock|backordered|discontinued|ships? |lead time|call for)", x, re.I) and "stock" not in out:
            out["stock"] = x
    direct = any(x.startswith("Direct ship item") for x in blk)
    if "stock" in out:
        n = re.match(r"^(\d[\d,]*)\s+available", out["stock"], re.I)
        if n and int(n.group(1).replace(",", "")) >= max(qty, 1):
            out["lead"] = (1, 7) if not direct else (3, 10)
        else:
            lt = lead_from_text(out["stock"])
            if lt and not n:
                out["lead"] = lt
        if direct:
            out["stock"] += " (direct ship from the maker's warehouse)"
    if "unit_price" in out:
        out["breaks"] = f"${out['unit_price']:,.2f} each"
    return out


def digikey(lines, pn, qty, unit):
    """DigiKey product page: 'DigiKey Part Number', 'Manufacturer Standard Lead Time', 'In-Stock: N', price table."""
    out = {}
    def after(label):
        for k, x in enumerate(lines[:-1]):
            if x == label:
                return lines[k + 1]
        return ""
    dk, std = after("DigiKey Part Number"), after("Manufacturer Standard Lead Time")
    stock = next((x for x in lines if re.match(r"^(In-Stock:\s*[\d,]+|Out of Stock|0 In Stock|Marketplace Product)", x, re.I)), "")
    tiers = []
    try:
        k = next(k for k, x in enumerate(lines) if x.replace("\t", " ").strip() == "Unit Price Ext Price")
        k += 1
        while k + 1 < len(lines) and re.match(r"^[\d,]+$", lines[k]) and lines[k + 1].startswith("$"):
            tiers.append((int(lines[k].replace(",", "")), m2f(re.search(MONEY, lines[k + 1]).group(1))))
            k += 2
    except StopIteration:
        pass
    if tiers:
        n = max(qty, 1)
        fit = [p for q, p in tiers if q <= n]
        out["unit_price"] = round(fit[-1] if fit else tiers[0][1], 4)
        out["breaks"] = "; ".join(f"{q}+: ${p:,.4g}" if p < 1 else f"{q}+: ${p:,.2f}" for q, p in tiers[:5]) + (f" (DigiKey {dk})" if dk else "")
    if stock or std:
        out["stock"] = "; ".join(x for x in (stock, f"manufacturer standard lead time {std}" if std else "") if x)
    m = re.match(r"In-Stock:\s*([\d,]+)", stock, re.I)
    if m and int(m.group(1).replace(",", "")) >= max(qty, 1):
        out["lead"] = (1, 5)
    elif std:
        lt = lead_from_text(std)
        if lt:
            out["lead"] = lt
    out["dk_pn"] = dk
    return out

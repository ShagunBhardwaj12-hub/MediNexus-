# """Forecasting, risk scoring, constrained redistribution and what-if simulation."""
# import json, math, statistics as st, datetime as dt
# from db import get, audit

# Z80, Z95 = 1.28, 1.65                  # 80% forecast range, 95% service level for safety stock
# SPEED_KMH, HANDLING_H = 30.0, 2.0      # urban road speed, loading/unloading time
# COLD_MAX_H = 6.0                       # max transit time for cold-chain medicines
# MIN_SHELF_DAYS = 14                    # remaining shelf life required at arrival
# DONOR_BUFFER_DAYS = 14                 # donor keeps lead time + this many days of its own demand
# HORIZON = 60


# def holt(hist, horizon=HORIZON, mult=1.0):
#     """Damped-trend exponential smoothing. Returns (daily forecast path, daily std-dev)."""
#     a, b, phi = 0.3, 0.1, 0.9
#     level, trend = hist[0], 0.0
#     for y in hist[1:]:
#         prev = level
#         level = a * y + (1 - a) * (level + phi * trend)
#         trend = b * (level - prev) + (1 - b) * phi * trend
#     path, acc = [], 0.0
#     for k in range(1, horizon + 1):
#         acc += phi ** k
#         path.append(max(0.0, level + acc * trend) * mult)
#     return path, (st.pstdev(hist) if len(hist) > 1 else 0.0) * mult


# def days_until(stock, path):
#     acc = 0.0
#     for i, d in enumerate(path):
#         if d and acc + d >= stock:
#             return i + (stock - acc) / d
#         acc += d
#     tail = path[-1] if path else 0
#     return len(path) + (stock - acc) / tail if tail > 0 else 999.0


# def cum(path, d):
#     d = max(0, int(d))
#     return sum(path[:d]) + (path[-1] * (d - len(path)) if d > len(path) else 0)


# def haversine(a, b):
#     p1, p2 = math.radians(a[0]), math.radians(b[0])
#     h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
#     return 6371 * 2 * math.asin(math.sqrt(h))


# def build_rows(city, mult=1.0, delay=0):
#     """One row per (medicine, facility) with forecast, safety stock, risk and batch-level expiry risk."""
#     today = dt.date.today()
#     with get() as c:
#         facs = c.execute("SELECT * FROM facilities WHERE city=? ORDER BY id", (city,)).fetchall()
#         meds = c.execute("SELECT * FROM medicines WHERE city=? ORDER BY id", (city,)).fetchall()
#         bats = c.execute("SELECT b.* FROM batches b JOIN facilities f ON f.id=b.facility_id WHERE f.city=? AND b.qty>0 ORDER BY b.expiry", (city,)).fetchall()
#         hist = c.execute("SELECT c.facility_id,c.medicine_id,c.units FROM consumption c JOIN facilities f ON f.id=c.facility_id WHERE f.city=? ORDER BY c.day", (city,)).fetchall()
#     B, H = {}, {}
#     for b in bats:
#         B.setdefault((b["facility_id"], b["medicine_id"]), []).append(dict(id=b["id"], batch_no=b["batch_no"], qty=b["qty"], days=(dt.date.fromisoformat(b["expiry"]) - today).days))
#     for h in hist:
#         H.setdefault((h["facility_id"], h["medicine_id"]), []).append(h["units"])
#     rows = []
#     for m in meds:
#         for f in facs:
#             bl = B.get((f["id"], m["id"]), [])
#             stock = sum(b["qty"] for b in bl)
#             path, sigma = holt(H.get((f["id"], m["id"])) or [0.0], mult=mult)
#             lead = m["lead_days"] + int(delay)
#             safety = math.ceil(Z95 * sigma * math.sqrt(lead))
#             rop = math.ceil(cum(path, lead) + safety)
#             dl = days_until(stock, path)
#             dp = days_until(stock, [d + Z80 * sigma for d in path])
#             risk = "Critical" if dl < lead else "High" if (dp < lead or stock < rop) else "Healthy"
#             run = 0
#             for b in bl:  # FEFO: units still unsold when the batch expires are at risk
#                 run += b["qty"]
#                 b["at_risk"] = max(0, min(b["qty"], math.ceil(run - cum(path, b["days"]))))
#             rows.append(dict(
#                 facility_id=f["id"], facility=f["name"], short=f["short"], lat=f["lat"], lng=f["lng"], cold_storage=bool(f["cold_storage"]),
#                 medicine_id=m["id"], medicine=m["name"], cost=m["cost"], cold=bool(m["cold_chain"]), lead=lead, lead_base=m["lead_days"],
#                 stock=stock, daily=sum(path[:15]) / 15, sigma=sigma, safety=safety, rop=rop,
#                 f7=sum(path[:7]), f15=sum(path[:15]), f30=sum(path[:30]),
#                 b7=Z80 * sigma * math.sqrt(7), b15=Z80 * sigma * math.sqrt(15), b30=Z80 * sigma * math.sqrt(30),
#                 days_left=dl, days_pess=dp, risk=risk,
#                 need=max(0, math.ceil(cum(path, lead + 30) + safety - stock)),
#                 proj15=[round(max(0, stock - cum(path, i)), 1) for i in range(15)],
#                 expiry_w=round(sum(b["qty"] * b["days"] for b in bl) / stock) if stock else 0,
#                 units_at_risk=sum(b["at_risk"] for b in bl), batches=bl, path=path))
#     return rows


# def public(r):
#     return {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items() if k not in ("path", "batches")}


# def plan(r, donors):
#     """Best feasible donor for recipient row r, after checking every constraint. Rejections are kept for explanation."""
#     best, rejected = None, []
#     for d in donors:
#         dist = haversine((r["lat"], r["lng"]), (d["lat"], d["lng"])) * 1.3
#         hours = dist / SPEED_KMH + HANDLING_H
#         keep = math.ceil(cum(d["path"], d["lead"] + DONOR_BUFFER_DAYS) + d["safety"])
#         avail = d["stock"] - keep
#         why = None
#         if r["cold"] and not r["cold_storage"]:
#             why = "recipient has no cold storage"
#         elif r["cold"] and hours > COLD_MAX_H:
#             why = f"cold-chain transit {hours:.1f} h exceeds the {COLD_MAX_H:.0f} h limit"
#         elif hours / 24 >= r["days_left"]:
#             why = f"would arrive in {hours:.1f} h, after the expected stock-out"
#         elif avail <= 0:
#             why = f"donor would fall below its minimum stock (needs {keep}, has {d['stock']})"
#         if why:
#             rejected.append(dict(facility=d["short"], reason=why))
#             continue
#         need, left, alloc, picks = r["need"], avail, 0, []
#         for b in d["batches"]:  # earliest expiry first
#             shelf = b["days"] - math.ceil(hours / 24)
#             if shelf < MIN_SHELF_DAYS:
#                 continue
#             take = min(b["qty"], math.floor(r["daily"] * shelf - r["stock"] - alloc), need, left)
#             if take > 0:
#                 picks.append(dict(batch_id=b["id"], batch_no=b["batch_no"], qty=take, expires_in_days=b["days"], shelf_at_arrival=shelf, rescued=min(take, b["at_risk"])))
#                 alloc, need, left = alloc + take, need - take, left - take
#         qty = sum(p["qty"] for p in picks)
#         if qty <= 0:
#             rejected.append(dict(facility=d["short"], reason="no batch has enough remaining shelf life for the recipient to use"))
#             continue
#         rescued = sum(p["rescued"] for p in picks)
#         score = qty + 0.5 * rescued - 2 * hours
#         if not best or score > best["score"]:
#             best = dict(d=d, dist=dist, hours=hours, keep=keep, picks=picks, qty=qty, rescued=rescued, score=score)
#     out = dict(medicine=r["medicine"], medicine_id=r["medicine_id"], to=r["facility"], to_id=r["facility_id"], to_short=r["short"], need=r["need"], severity=r["risk"], rejected=rejected)
#     why = [f"{r['short']} holds {r['stock']} units of {r['medicine']}. Forecast demand is {r['daily']:.1f}/day (next 7 days: {r['f7']:.0f} ±{r['b7']:.0f}), so stock lasts about {r['days_left']:.1f} days (worst case {r['days_pess']:.1f})."]
#     if r["days_left"] < r["lead"]:
#         why.append(f"Supplier lead time is {r['lead']} days, so a new order would arrive {r['lead'] - r['days_left']:.1f} days too late.")
#     if not best:
#         out.update(status="No feasible transfer", qty=0, batches=[], checks=[], po_qty=math.ceil(r["need"] / 10) * 10)
#         out["explanation"] = why + ["No donor passed every constraint. Raise a purchase order instead."]
#         return out
#     d, hrs = best["d"], best["hours"]
#     mins = min(p["shelf_at_arrival"] for p in best["picks"])
#     why.append(f"{d['short']} has {d['stock']} units and must keep {best['keep']} ({d['lead'] + DONOR_BUFFER_DAYS} days of its own demand plus {d['safety']} safety stock), so {d['stock'] - best['keep']} are available.")
#     if best["rescued"]:
#         why.append(f"{best['rescued']} of the transferred units would otherwise expire unused at {d['short']}.")
#     why.append(f"Distance about {best['dist']:.0f} km, transit {hrs:.1f} h, so it arrives {r['days_left'] - hrs / 24:.1f} days before stock-out.")
#     out.update(status="Feasible", qty=best["qty"], batches=best["picks"], transit_hours=round(hrs, 1), distance_km=round(best["dist"], 1),
#                from_=d["facility"], from_id=d["facility_id"], from_short=d["short"], rescued=best["rescued"], po_qty=math.ceil(max(0, r["need"] - best["qty"]) / 10) * 10,
#                explanation=why, checks=[
#                    dict(name="Donor keeps minimum stock", ok=True, detail=f"keeps {d['stock'] - best['qty']} >= {best['keep']}"),
#                    dict(name="Batch shelf life at arrival", ok=True, detail=f"at least {mins} days (minimum {MIN_SHELF_DAYS})"),
#                    dict(name="Arrives before stock-out", ok=True, detail=f"{hrs:.1f} h vs {r['days_left']:.1f} days"),
#                    dict(name="Cold chain", ok=True, detail="cold storage verified" if r["cold"] else "not required"),
#                    dict(name="Recipient can use it before expiry", ok=True, detail="demand covers every transferred batch")])
#     out["from"] = out.pop("from_")
#     return out


# def proposals(city, mult=1.0, delay=0, rows=None):
#     R = rows or build_rows(city, mult, delay)
#     out = []
#     for r in sorted((x for x in R if x["risk"] != "Healthy" and x["need"] > 0), key=lambda x: x["days_left"]):
#         out.append(plan(r, [x for x in R if x["medicine_id"] == r["medicine_id"] and x is not r]))
#     return out


# def apply_transfer(city, medicine_id, to_id, user):
#     """Re-validate on the server, then move the exact batches and write transfer + audit records."""
#     p = next((x for x in proposals(city) if x["medicine_id"] == medicine_id and x["to_id"] == to_id and x["status"] == "Feasible"), None)
#     if not p:
#         raise ValueError("No valid transfer: stock changed or a constraint failed")
#     with get() as c:
#         for pk in p["batches"]:
#             b = c.execute("SELECT * FROM batches WHERE id=?", (pk["batch_id"],)).fetchone()
#             c.execute("UPDATE batches SET qty=qty-? WHERE id=?", (pk["qty"], b["id"]))
#             ex = c.execute("SELECT id FROM batches WHERE facility_id=? AND medicine_id=? AND batch_no=? AND expiry=?", (to_id, medicine_id, b["batch_no"], b["expiry"])).fetchone()
#             if ex:
#                 c.execute("UPDATE batches SET qty=qty+? WHERE id=?", (pk["qty"], ex["id"]))
#             else:
#                 c.execute("INSERT INTO batches(facility_id,medicine_id,batch_no,qty,expiry) VALUES(?,?,?,?,?)", (to_id, medicine_id, b["batch_no"], pk["qty"], b["expiry"]))
#         c.execute("INSERT INTO transfers(city,medicine_id,from_id,to_id,qty,batches,status,explanation,approved_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
#                   (city, medicine_id, p["from_id"], to_id, p["qty"], json.dumps(p["batches"]), "Completed", " ".join(p["explanation"]), user, dt.datetime.now().isoformat(timespec="seconds")))
#         audit(c, user, "TRANSFER_APPROVED", f"{p['qty']} x {p['medicine']}: {p['from_short']} -> {p['to_short']}")
#     return p


# def simulate(city, mult, delay):
#     base, scen = build_rows(city), build_rows(city, mult, delay)
#     B = {(r["facility_id"], r["medicine_id"]): r for r in base}
#     rows = []
#     for s in scen:
#         b = B[(s["facility_id"], s["medicine_id"])]
#         if s["risk"] != "Healthy" or b["risk"] != s["risk"]:
#             rows.append(dict(facility=s["short"], medicine=s["medicine"], days_before=round(b["days_left"], 1), days_after=round(s["days_left"], 1),
#                              risk_before=b["risk"], risk_after=s["risk"], extra_need=max(0, s["need"] - b["need"])))
#     props = proposals(city, mult, delay, scen)
#     needed, covered = sum(p["need"] for p in props), sum(p["qty"] for p in props)
#     summary = dict(newly_at_risk=sum(1 for r in rows if r["risk_before"] == "Healthy" and r["risk_after"] != "Healthy"),
#                    extra_units=sum(r["extra_need"] for r in rows), units_needed=needed, covered_by_transfers=covered, gap_to_procure=max(0, needed - covered))
#     return dict(summary=summary, rows=rows, proposals=props)


# def insights(city):
#     R = build_rows(city)
#     P = {(p["medicine_id"], p["to_id"]): p for p in proposals(city, rows=R)}
#     out = []
#     for r in sorted((x for x in R if x["risk"] != "Healthy"), key=lambda x: x["days_left"]):
#         p = P.get((r["medicine_id"], r["facility_id"]))
#         facts = [f"Stock {r['stock']} units; forecast {r['daily']:.1f}/day (80% range ±{r['b7']:.0f} per week).",
#                  f"Expected stock-out in {r['days_left']:.1f} days (worst case {r['days_pess']:.1f}); supplier lead time {r['lead']} days.",
#                  f"Safety stock {r['safety']} units, reorder point {r['rop']} units."]
#         if p and p["status"] == "Feasible":
#             action = f"Transfer {p['qty']} units from {p['from_short']} ({p['transit_hours']} h away)" + (f", then order {p['po_qty']} more." if p["po_qty"] else ".")
#         else:
#             action = f"Order {math.ceil(r['need'] / 10) * 10} units now; no donor passed the safety checks."
#         out.append(dict(severity=r["risk"], title=f"{r['medicine']} at {r['short']}", facts=facts, action=action))
#     return out

"""Forecasting, risk scoring, constrained redistribution and what-if simulation."""
import json
import math
import statistics as st
import datetime as dt
from db import get, audit

Z80, Z95 = 1.28, 1.65
SPEED_KMH, HANDLING_H = 30.0, 2.0
COLD_MAX_H = 6.0
MIN_SHELF_DAYS = 14
DONOR_BUFFER_DAYS = 14
HORIZON = 60


def holt(hist, horizon=HORIZON, mult=1.0):
    """Damped-trend Holt forecast with residual-based uncertainty estimate."""
    values = [max(0.0, float(x)) for x in hist] or [0.0]
    alpha, beta, phi = 0.30, 0.10, 0.90
    level, trend = values[0], 0.0
    errors = []
    for actual in values[1:]:
        predicted = max(0.0, level + phi * trend)
        errors.append(actual - predicted)
        previous = level
        level = alpha * actual + (1-alpha) * (level + phi*trend)
        trend = beta * (level-previous) + (1-beta)*phi*trend
    sigma = st.pstdev(errors) if len(errors) > 1 else (st.pstdev(values) if len(values) > 1 else 0.0)
    path, damped_sum = [], 0.0
    for step in range(1, horizon+1):
        damped_sum += phi**step
        path.append(max(0.0, level + damped_sum*trend) * mult)
    return path, sigma * mult


def days_until(stock, path):
    stock = max(0.0, float(stock))
    used = 0.0
    if stock <= 0:
        return 0.0
    for i, demand in enumerate(path):
        demand = max(0.0, demand)
        if demand and used + demand >= stock:
            return i + (stock-used)/demand
        used += demand
    tail = path[-1] if path else 0.0
    return len(path) + (stock-used)/tail if tail > 0 else 999.0


def cum(path, days):
    """Cumulative demand for fractional days; extend the final rate beyond horizon."""
    days = max(0.0, float(days))
    whole = int(days)
    fraction = days - whole
    total = sum(path[:whole])
    if fraction and whole < len(path):
        total += path[whole] * fraction
    elif whole > len(path):
        total += path[-1] * (whole-len(path)+fraction) if path else 0.0
    return total


def haversine(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    h = math.sin((p2-p1)/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(math.radians(b[1]-a[1])/2)**2
    return 6371 * 2 * math.asin(math.sqrt(h))


def build_rows(city, mult=1.0, delay=0):
    """One row per medicine/facility with forecast, safety stock, risk and batch expiry risk."""
    today = dt.date.today()
    with get() as c:
        facilities = c.execute("SELECT * FROM facilities WHERE city=? ORDER BY id", (city,)).fetchall()
        medicines = c.execute("SELECT * FROM medicines WHERE city=? ORDER BY id", (city,)).fetchall()
        batches = c.execute(
            """SELECT b.* FROM batches b JOIN facilities f ON f.id=b.facility_id
               WHERE f.city=? AND b.qty>0 ORDER BY b.expiry,b.id""", (city,)
        ).fetchall()
        history = c.execute(
            """SELECT c.facility_id,c.medicine_id,c.units FROM consumption c
               JOIN facilities f ON f.id=c.facility_id WHERE f.city=? ORDER BY c.day""", (city,)
        ).fetchall()

    batch_map, hist_map = {}, {}
    for batch in batches:
        days = (dt.date.fromisoformat(batch["expiry"]) - today).days
        batch_map.setdefault((batch["facility_id"], batch["medicine_id"]), []).append(
            {"id":batch["id"], "batch_no":batch["batch_no"], "qty":batch["qty"], "days":days}
        )
    for item in history:
        hist_map.setdefault((item["facility_id"], item["medicine_id"]), []).append(item["units"])

    rows = []
    for med in medicines:
        for facility in facilities:
            batch_list = batch_map.get((facility["id"], med["id"]), [])
            stock = sum(b["qty"] for b in batch_list)
            path, sigma = holt(hist_map.get((facility["id"], med["id"])) or [0.0], mult=mult)
            lead = int(med["lead_days"]) + int(delay)
            safety = math.ceil(Z95 * sigma * math.sqrt(max(1, lead)))
            reorder_point = math.ceil(cum(path, lead) + safety)
            expected_days = days_until(stock, path)

            # A cumulative 80% stress path: uncertainty grows with sqrt(time), not linearly.
            stress_path = []
            previous_band = 0.0
            for day, demand in enumerate(path, 1):
                band = Z80 * sigma * math.sqrt(day)
                stress_path.append(demand + max(0.0, band-previous_band))
                previous_band = band
            pessimistic_days = days_until(stock, stress_path)
            risk = (
                "Critical" if expected_days < lead else
                "High" if (pessimistic_days < lead or stock < reorder_point) else
                "Healthy"
            )

            running = 0
            for batch in batch_list:  # FEFO: estimate units remaining when each batch expires
                running += batch["qty"]
                batch["at_risk"] = max(0, min(batch["qty"], math.ceil(running-cum(path, batch["days"]))))
            daily = sum(path[:15])/15 if path else 0.0
            need = max(0, math.ceil(cum(path, lead+30)+safety-stock))
            rows.append({
                "facility_id":facility["id"], "facility":facility["name"], "short":facility["short"],
                "lat":facility["lat"], "lng":facility["lng"], "cold_storage":bool(facility["cold_storage"]),
                "medicine_id":med["id"], "medicine":med["name"], "cost":med["cost"],
                "cold":bool(med["cold_chain"]), "lead":lead, "lead_base":med["lead_days"],
                "stock":stock, "daily":daily, "sigma":sigma, "safety":safety, "rop":reorder_point,
                "f7":sum(path[:7]), "f15":sum(path[:15]), "f30":sum(path[:30]),
                "b7":Z80*sigma*math.sqrt(7), "b15":Z80*sigma*math.sqrt(15), "b30":Z80*sigma*math.sqrt(30),
                "days_left":expected_days, "days_pess":pessimistic_days, "risk":risk, "need":need,
                "proj15":[round(max(0,stock-cum(path,day)),1) for day in range(15)],
                "expiry_w":round(sum(b["qty"]*b["days"] for b in batch_list)/stock) if stock else 0,
                "units_at_risk":sum(b["at_risk"] for b in batch_list), "batches":batch_list, "path":path
            })
    return rows


def public(row):
    return {
        key: (round(value, 2) if isinstance(value, float) else value)
        for key, value in row.items() if key not in ("path", "batches")
    }


def plan(recipient, donors, reserved_batches=None):
    """Choose the best donor while accounting for stock already reserved for earlier proposals."""
    reserved_batches = reserved_batches if reserved_batches is not None else {}
    best, rejected = None, []
    for donor in donors:
        distance = haversine((recipient["lat"],recipient["lng"]), (donor["lat"],donor["lng"])) * 1.3
        hours = distance/SPEED_KMH + HANDLING_H
        keep = math.ceil(cum(donor["path"], donor["lead"]+DONOR_BUFFER_DAYS) + donor["safety"])
        reserved_from_donor = sum(reserved_batches.get(b["id"],0) for b in donor["batches"])
        available = donor["stock"] - keep - reserved_from_donor
        reason = None
        if recipient["cold"] and not recipient["cold_storage"]:
            reason = "recipient has no cold storage"
        elif recipient["cold"] and hours > COLD_MAX_H:
            reason = f"cold-chain transit {hours:.1f} h exceeds the {COLD_MAX_H:.0f} h limit"
        elif hours/24 >= recipient["days_left"]:
            reason = f"would arrive in {hours:.1f} h, after the expected stock-out"
        elif available <= 0:
            reason = f"donor would fall below its minimum stock (needs {keep}, has {donor['stock']}; {reserved_from_donor} already reserved)"
        if reason:
            rejected.append({"facility":donor["short"],"reason":reason})
            continue

        remaining_need = recipient["need"]
        donor_left = available
        allocated = 0
        picks = []
        for batch in donor["batches"]:  # batches are ordered FEFO
            batch_left = batch["qty"] - reserved_batches.get(batch["id"],0)
            if batch_left <= 0:
                continue
            shelf_at_arrival = batch["days"] - math.ceil(hours/24)
            if shelf_at_arrival < MIN_SHELF_DAYS:
                continue
            recipient_capacity = math.floor(recipient["daily"]*shelf_at_arrival-recipient["stock"]-allocated)
            take = min(batch_left, recipient_capacity, remaining_need, donor_left)
            if take > 0:
                picks.append({
                    "batch_id":batch["id"], "batch_no":batch["batch_no"], "qty":take,
                    "expires_in_days":batch["days"], "shelf_at_arrival":shelf_at_arrival,
                    "rescued":min(take,batch["at_risk"])
                })
                allocated += take
                remaining_need -= take
                donor_left -= take
            if remaining_need <= 0 or donor_left <= 0:
                break

        quantity = sum(p["qty"] for p in picks)
        if quantity <= 0:
            rejected.append({"facility":donor["short"],"reason":"no batch has enough remaining shelf life and available quantity"})
            continue
        rescued = sum(p["rescued"] for p in picks)
        score = quantity + 0.5*rescued - 2*hours
        if best is None or score > best["score"]:
            best = {
                "donor":donor, "distance":distance, "hours":hours, "keep":keep,
                "picks":picks, "qty":quantity, "rescued":rescued, "score":score
            }

    result = {
        "medicine":recipient["medicine"], "medicine_id":recipient["medicine_id"],
        "to":recipient["facility"], "to_id":recipient["facility_id"], "to_short":recipient["short"],
        "need":recipient["need"], "severity":recipient["risk"], "rejected":rejected
    }
    explanation = [
        f"{recipient['short']} holds {recipient['stock']} units of {recipient['medicine']}. "
        f"Forecast demand is {recipient['daily']:.1f}/day; stock lasts about {recipient['days_left']:.1f} days "
        f"(stress case {recipient['days_pess']:.1f})."
    ]
    if recipient["days_left"] < recipient["lead"]:
        explanation.append(
            f"Supplier lead time is {recipient['lead']} days, so a new order may arrive "
            f"{recipient['lead']-recipient['days_left']:.1f} days too late."
        )
    if best is None:
        result.update(
            status="No feasible transfer", qty=0, batches=[], checks=[],
            po_qty=math.ceil(recipient["need"]/10)*10,
            explanation=explanation+["No donor passed every configured safety constraint. Raise a purchase order instead."]
        )
        return result

    donor, hours = best["donor"], best["hours"]
    min_shelf = min(p["shelf_at_arrival"] for p in best["picks"])
    explanation.append(
        f"{donor['short']} has {donor['stock']} units; it must retain {best['keep']} units "
        f"for its own lead-time demand and safety buffer."
    )
    if best["rescued"]:
        explanation.append(f"{best['rescued']} transferred units are estimated to be at expiry risk at the donor.")
    explanation.append(
        f"Estimated road distance is {best['distance']:.1f} km and transit is {hours:.1f} hours."
    )
    result.update(
        status="Feasible", qty=best["qty"], batches=best["picks"],
        transit_hours=round(hours,1), distance_km=round(best["distance"],1),
        from_=donor["facility"], from_id=donor["facility_id"], from_short=donor["short"],
        rescued=best["rescued"],
        po_qty=math.ceil(max(0,recipient["need"]-best["qty"])/10)*10,
        explanation=explanation,
        checks=[
            {"name":"Donor keeps minimum stock","ok":True,"detail":f"retains at least {best['keep']} units"},
            {"name":"Batch shelf life at arrival","ok":True,"detail":f"minimum selected shelf life {min_shelf} days; threshold {MIN_SHELF_DAYS}"},
            {"name":"Arrives before stock-out","ok":True,"detail":f"{hours:.1f} h transit vs {recipient['days_left']:.1f} days of cover"},
            {"name":"Cold chain","ok":True,"detail":"recipient storage and configured transit-time rule passed" if recipient["cold"] else "not required"},
            {"name":"Recipient can use stock before expiry","ok":True,"detail":"estimated demand before expiry covers transferred quantity"}
        ]
    )
    result["from"] = result.pop("from_")
    return result


def proposals(city, mult=1.0, delay=0, rows=None):
    """Generate urgency-ordered proposals with a shared reservation ledger."""
    all_rows = rows if rows is not None else build_rows(city,mult,delay)
    reserved = {}
    output = []
    recipients = sorted(
        (r for r in all_rows if r["risk"] != "Healthy" and r["need"] > 0),
        key=lambda r:(r["days_left"], 0 if r["risk"]=="Critical" else 1, r["medicine_id"], r["facility_id"])
    )
    for recipient in recipients:
        donors = [r for r in all_rows if r["medicine_id"]==recipient["medicine_id"] and r is not recipient]
        proposal = plan(recipient,donors,reserved)
        output.append(proposal)
        if proposal["status"] == "Feasible":
            for batch in proposal["batches"]:
                reserved[batch["batch_id"]] = reserved.get(batch["batch_id"],0) + batch["qty"]
    return output


def apply_transfer(city, medicine_id, to_id, user):
    """Recalculate and apply exact batch movements inside one write-locked transaction."""
    with get() as c:
        c.execute("BEGIN IMMEDIATE")
        # The write lock prevents another approval or stock update from changing the plan mid-commit.
        rows = build_rows(city)
        proposal = next(
            (p for p in proposals(city,rows=rows)
             if p["medicine_id"]==medicine_id and p["to_id"]==to_id and p["status"]=="Feasible"),
            None
        )
        if proposal is None:
            raise ValueError("No valid transfer: stock changed or a safety constraint failed")

        donor_id = proposal["from_id"]
        total_moved = 0
        for pick in proposal["batches"]:
            batch = c.execute(
                "SELECT * FROM batches WHERE id=? AND facility_id=? AND medicine_id=?",
                (pick["batch_id"],donor_id,medicine_id)
            ).fetchone()
            if batch is None or batch["qty"] < pick["qty"]:
                raise ValueError("A selected donor batch changed; transfer cancelled")
            update = c.execute(
                "UPDATE batches SET qty=qty-? WHERE id=? AND facility_id=? AND medicine_id=? AND qty>=?",
                (pick["qty"],pick["batch_id"],donor_id,medicine_id,pick["qty"])
            )
            if update.rowcount != 1:
                raise ValueError("Donor batch quantity changed; transfer cancelled")

            existing = c.execute(
                """SELECT id FROM batches WHERE facility_id=? AND medicine_id=?
                   AND batch_no=? AND expiry=?""",
                (to_id,medicine_id,batch["batch_no"],batch["expiry"])
            ).fetchone()
            if existing:
                c.execute("UPDATE batches SET qty=qty+? WHERE id=?",(pick["qty"],existing["id"]))
            else:
                c.execute(
                    """INSERT INTO batches(facility_id,medicine_id,batch_no,qty,expiry)
                       VALUES(?,?,?,?,?)""",
                    (to_id,medicine_id,batch["batch_no"],pick["qty"],batch["expiry"])
                )
            total_moved += pick["qty"]

        if total_moved != proposal["qty"]:
            raise ValueError("Transfer quantity mismatch; all changes rolled back")

        c.execute(
            """INSERT INTO transfers(city,medicine_id,from_id,to_id,qty,batches,status,
               explanation,approved_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (city,medicine_id,donor_id,to_id,total_moved,json.dumps(proposal["batches"]),
             "Completed"," ".join(proposal["explanation"]),str(user)[:120],
             dt.datetime.now().isoformat(timespec="seconds"))
        )
        audit(c,user,"TRANSFER_APPROVED",
              f"{total_moved} x {proposal['medicine']}: {proposal['from_short']} -> {proposal['to_short']}")
        return proposal


def simulate(city, mult, delay):
    base_rows = build_rows(city)
    scenario_rows = build_rows(city,mult,delay)
    baseline = {(r["facility_id"],r["medicine_id"]):r for r in base_rows}
    changed = []
    
    for scenario in scenario_rows:
        base = baseline[(scenario["facility_id"],scenario["medicine_id"])]
        if scenario["risk"] != "Healthy" or base["risk"] != scenario["risk"]:
            changed.append({
                "facility":scenario["short"],"medicine":scenario["medicine"],
                "days_before":round(base["days_left"],1),"days_after":round(scenario["days_left"],1),
                "risk_before":base["risk"],"risk_after":scenario["risk"],
                "extra_need":max(0,scenario["need"]-base["need"])
            })
            
    planned = proposals(city,mult,delay,scenario_rows)
    needed = sum(p["need"] for p in planned)
    covered = sum(p["qty"] for p in planned)
    summary = {
        "newly_at_risk":sum(1 for r in changed if r["risk_before"]=="Healthy" and r["risk_after"]!="Healthy"),
        "extra_units":sum(r["extra_need"] for r in changed),
        "units_needed":needed,"covered_by_transfers":covered,
        "gap_to_procure":max(0,needed-covered)
    }
    return {"summary":summary,"rows":changed,"proposals":planned}


def insights(city):
    all_rows = build_rows(city)
    proposal_map = {
        (p["medicine_id"],p["to_id"]):p for p in proposals(city,rows=all_rows)
        }
    output = []
    
    for row in sorted((r for r in all_rows if r["risk"]!="Healthy"),key=lambda r:r["days_left"]):
        proposal = proposal_map.get((row["medicine_id"],row["facility_id"]))
        facts = [
            f"Stock {row['stock']} units; forecast {row['daily']:.1f}/day (80% 7-day demand band ±{row['b7']:.0f}).",
            f"Expected stock-out in {row['days_left']:.1f} days (stress case {row['days_pess']:.1f}); supplier lead time {row['lead']} days.",
            f"Safety stock {row['safety']} units; reorder point {row['rop']} units."
        ]
        
        if proposal and proposal["status"]=="Feasible":
            action = f"Transfer {proposal['qty']} units from {proposal['from_short']} ({proposal['transit_hours']} h estimated transit)"
            if proposal["po_qty"]:
                action += f", then procure {proposal['po_qty']} additional units."
            else:
                action += "."
        else:
            action = f"Procure {math.ceil(row['need']/10)*10} units; no donor passed the configured checks."
        output.append({"severity":row["risk"],"title":f"{row['medicine']} at {row['short']}","facts":facts,"action":action})
    return output

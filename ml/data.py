"""Seeded FEATURE simulation; no imagery, data downloads, declarations or real farms."""
from datetime import date, datetime, time, timedelta, timezone
import math
import random

from ml.common import digest

FEATURE_ORDER = [
    "optical_count", "radar_count", "ndvi_mean", "ndvi_max_so_far",
    "ndvi_last", "ndvi_change", "ndvi_integral_so_far", "ndre_mean",
    "ndmi_mean", "vv_mean", "vh_mean", "radar_change", "cloud_fraction",
    "missing_fraction", "max_optical_gap_days", "prefix_days", "boundary_fraction",
]


def end_of_day(value):
    return datetime.combine(date.fromisoformat(value), time.max, timezone.utc)


def generate(cfg):
    rng = random.Random(cfg["seed"])
    units, labels, observations = [], [], []
    start = date(cfg["season"], 3, 1)
    for holding in range(cfg["holdings"]):
        group = f"synthetic-h{holding:04d}"
        # One spatial cluster per holding, 10 km apart; local parcels do not overlap.
        hx = 4_500_000 + (holding % 18) * 10_000
        hy = 3_900_000 + (holding // 18) * 10_000
        holding_effect = rng.gauss(0, 0.025)
        for parcel in range(cfg["parcelsPerHolding"]):
            uid = f"{group}-p{parcel}"
            crop = rng.choice(cfg["classes"])
            width, height = rng.randint(55, 190), rng.randint(65, 210)
            x, y = hx + parcel * 350, hy
            ring = [[x, y], [x + width, y], [x + width, y + height], [x, y + height], [x, y]]
            boundary = min(0.95, 1 - max(0, width - 20) * max(0, height - 20) / (width * height))
            quality = rng.random()
            unit = {
                "analysisUnitId": uid, "holdingId": group, "spatialGroupId": group,
                "geometryVersion": cfg["geometryVersion"], "geometry": {"type": "Polygon", "coordinates": [ring]},
                "geometryHash": digest(ring), "crs": "EPSG:3035", "areaM2": width * height,
                "boundaryFraction": boundary, "officialParcel": False, "region": cfg["region"],
                "season": cfg["season"], "sizeBand": "small" if width * height < 15000 else "large",
                "stressBand": "cloud-heavy" if quality < 0.22 else "normal",
            }
            units.append(unit)
            # Target confidence/source NEVER appear in an observation or feature vector.
            labels.append({"analysisUnitId": uid, "target": crop, "targetConfidence": 1.0,
                           "labelSource": "synthetic-latent-class-v1", "independentlyInspected": False})
            phase = {"WHEAT": 90, "BARLEY": 75, "MAIZE": 150, "GRASS": 115, "OTHER": 120}[crop]
            phase += rng.gauss(0, 10)
            amplitude = {"WHEAT": .68, "BARLEY": .58, "MAIZE": .72, "GRASS": .45, "OTHER": .30}[crop]
            for day in range(0, 221, 9):
                acquired = datetime.combine(start + timedelta(days=day), time(10), timezone.utc)
                available = acquired + timedelta(days=rng.choice([1, 2, 3, 8, 18]))
                signal = .13 + amplitude * math.exp(-((day - phase) / 47) ** 2) + holding_effect
                if crop == "GRASS":
                    signal += .12 * math.sin(day / 13)
                cloud = rng.random()
                missing = rng.random() < (.75 if quality < .22 else .1)
                optical_valid = not missing and cloud < (.35 if quality < .22 else .8)
                radar_valid = rng.random() > (.75 if quality < .08 else .05)
                def noisy(v, sigma):
                    return round(v + rng.gauss(0, sigma), 8)
                observations.append({
                    "analysisUnitId": uid, "productId": f"SIM-v1-{uid}-{day:03d}",
                    "productVersion": "synthetic-s1-s2-like-v1", "acquiredAt": acquired.isoformat(),
                    "availableAt": available.isoformat(), "cloudFraction": round(cloud, 8),
                    "opticalValid": optical_valid, "radarValid": radar_valid,
                    "ndvi": noisy(signal, .065) if optical_valid else None,
                    "ndre": noisy(.45 * signal, .04) if optical_valid else None,
                    "ndmi": noisy(.38 * signal - .06, .04) if optical_valid else None,
                    "vv": noisy(-14 + 5 * signal, .7) if radar_valid else None,
                    "vh": noisy(-22 + 7 * signal, .9) if radar_valid else None,
                })
    return units, labels, observations


def split_units(units, cfg):
    groups = sorted({u["holdingId"] for u in units})
    random.Random(cfg["seed"] + 1).shuffle(groups)
    ntrain, nval = int(len(groups) * .6), int(len(groups) * .2)
    mapping = {g: "train" if i < ntrain else "validation" if i < ntrain + nval else "test"
               for i, g in enumerate(groups)}
    validation = sorted(g for g in groups if mapping[g] == "validation")
    calibration = set(validation[::2])
    rows = [{"analysisUnitId": u["analysisUnitId"], "holdingId": u["holdingId"],
             "spatialGroupId": u["spatialGroupId"], "geometryHash": u["geometryHash"],
             "split": mapping[u["holdingId"]],
             "validationRole": ("calibration" if u["holdingId"] in calibration else "threshold")
             if mapping[u["holdingId"]] == "validation" else None}
            for u in units]
    return {"version": "holding-spatial-split-v1", "seed": cfg["seed"] + 1, "rows": rows,
            "partitionHashes": {s: digest(sorted(r["analysisUnitId"] for r in rows if r["split"] == s))
                                for s in ["train", "validation", "test"]},
            "frozenTest": True, "allCutoffsStayWithUnit": True,
            "outOfTime": "NOT RUN: only synthetic season 2025",
            "outOfRegion": "NOT RUN: only synthetic Sweden Central"}


def assert_integrity(units, split):
    assert len({u["analysisUnitId"] for u in units}) == len(units), "duplicate unit"
    assert len({u["geometryHash"] for u in units}) == len(units), "duplicate geometry"
    for key in ["holdingId", "spatialGroupId", "geometryHash"]:
        seen = {}
        for row in split["rows"]:
            previous = seen.setdefault(row[key], row["split"])
            assert previous == row["split"], f"{key} leakage"
    for u in units:
        ring = u["geometry"]["coordinates"][0]
        assert ring[0] == ring[-1] and u["crs"] == "EPSG:3035"
        assert u["areaM2"] > 0 and not u["officialParcel"]
    # Axis-aligned synthetic rectangles: explicit overlap and close-neighbour checks.
    for i, a in enumerate(units):
        ar = a["geometry"]["coordinates"][0]
        for b in units[i + 1:]:
            br = b["geometry"]["coordinates"][0]
            overlap = min(ar[2][0], br[2][0]) > max(ar[0][0], br[0][0]) and min(ar[2][1], br[2][1]) > max(ar[0][1], br[0][1])
            assert not overlap, "overlapping geometries"
            if a["holdingId"] != b["holdingId"]:
                assert math.dist(ar[0], br[0]) > 2000, "nearby cross-holding geometry"


def prefix_features(unit, observations, cutoff):
    end = end_of_day(cutoff)
    start = datetime(unit["season"], 3, 1, tzinfo=timezone.utc)
    selected = sorted((o for o in observations
                       if o["analysisUnitId"] == unit["analysisUnitId"]
                       and start <= datetime.fromisoformat(o["acquiredAt"]) <= end
                       and datetime.fromisoformat(o["availableAt"]) <= end),
                      key=lambda o: o["acquiredAt"])
    optical = [o for o in selected if o["opticalValid"]]
    radar = [o for o in selected if o["radarValid"]]
    def mean(rows, key):
        return sum(o[key] for o in rows) / len(rows) if rows else None
    def change(rows, key):
        return rows[-1][key] - rows[0][key] if len(rows) >= 2 else None
    times = [start] + [datetime.fromisoformat(o["acquiredAt"]) for o in optical] + [end]
    integral = sum((optical[i]["ndvi"] + optical[i - 1]["ndvi"]) / 2 *
                   (datetime.fromisoformat(optical[i]["acquiredAt"]) -
                    datetime.fromisoformat(optical[i - 1]["acquiredAt"])).total_seconds() / 86400
                   for i in range(1, len(optical))) if len(optical) >= 2 else None
    values = [
        len(optical), len(radar), mean(optical, "ndvi"), max((o["ndvi"] for o in optical), default=None),
        optical[-1]["ndvi"] if optical else None, change(optical, "ndvi"), integral,
        mean(optical, "ndre"), mean(optical, "ndmi"), mean(radar, "vv"), mean(radar, "vh"),
        change(radar, "vh"), mean(selected, "cloudFraction"),
        1 - len(optical) / len(selected) if selected else 1.0,
        max((b - a).total_seconds() / 86400 for a, b in zip(times, times[1:])),
        (end - start).total_seconds() / 86400, unit["boundaryFraction"],
    ]
    return {"featureOrderVersion": "seasonal-prefix-v1", "asOfDate": cutoff,
            "availabilityCutoff": end.isoformat(), "values": dict(zip(FEATURE_ORDER, values))}


def quality_reason(values, cfg):
    if values["optical_count"] < cfg["minOptical"] or values["radar_count"] < cfg["minRadar"]:
        return "INSUFFICIENT_DATA"
    if values["boundary_fraction"] > cfg["maxBoundaryFraction"] or values["missing_fraction"] > cfg["maxMissingFraction"]:
        return "LOW_QUALITY"
    return None

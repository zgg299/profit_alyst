import sqlite3
from estimate_prices import get_device_estimate, get_labor_estimate
from database import DB_PATH

def enrich_devices(devices, region):
    enriched = []
    for d in devices:
        name = d.get("name", "")
        model = d.get("model", "")
        qty = d.get("quantity", 0)
        user_price = d.get("unit_price_ex_tax_provided")
        
        if user_price is not None and user_price > 0:
            unit_price = float(user_price)
            source = "user"
        else:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT unit_price_ex_tax FROM devices WHERE name=? AND model=?",
                (name, model)
            )
            row = cursor.fetchone()
            conn.close()
            if row:
                unit_price = row[0]
                source = "library"
            else:
                unit_price = get_device_estimate(name, model)
                if unit_price is not None:
                    source = "estimated"
                else:
                    unit_price = 0
                    source = "missing"
        
        enriched.append({
            "name": name,
            "model": model,
            "quantity": qty,
            "unit_price_ex_tax": float(unit_price) if unit_price else 0,
            "tax_rate": 0.13,
            "price_source": source
        })
    return enriched

def enrich_labor(labor, region):
    enriched = []
    for l in labor:
        skill = l.get("skill_level", "")
        man_days = l.get("man_days", 0)
        user_rate = l.get("daily_rate_ex_tax_provided")
        
        if user_rate is not None and user_rate > 0:
            daily_rate = float(user_rate)
            source = "user"
        else:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT daily_rate_ex_tax FROM labor WHERE region=? AND skill_level=?",
                (region, skill)
            )
            row = cursor.fetchone()
            if not row:
                cursor.execute(
                    "SELECT daily_rate_ex_tax FROM labor WHERE region='全国' AND skill_level=?",
                    (skill,)
                )
                row = cursor.fetchone()
            conn.close()
            if row:
                daily_rate = row[0]
                source = "library"
            else:
                daily_rate = get_labor_estimate(region, skill)
                if daily_rate is not None:
                    source = "estimated"
                else:
                    daily_rate = 0
                    source = "missing"
        
        enriched.append({
            "skill_level": skill,
            "man_days": man_days,
            "daily_rate_ex_tax": float(daily_rate) if daily_rate else 0,
            "tax_rate": 0.06,
            "price_source": source
        })
    return enriched
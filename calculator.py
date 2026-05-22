def calculate_revenue_and_profit(
    devices,          # list of dict: {quantity, unit_price_ex_tax, tax_rate}
    labor,            # list of dict: {man_days, daily_rate_ex_tax, tax_rate}
    travel_printing,
    rental_car,
    quote_coefficient,
    public_cost_ratio
):
    # 不含税总收入
    device_ex_tax = sum(d["quantity"] * d["unit_price_ex_tax"] for d in devices)
    labor_ex_tax = sum(l["man_days"] * l["daily_rate_ex_tax"] for l in labor)
    total_revenue_ex_tax = device_ex_tax + labor_ex_tax
    
    if total_revenue_ex_tax <= 0:
        return {"error": "设备与人工成本之和不能为0"}
    
    # 报价
    quote_ex_tax = total_revenue_ex_tax * quote_coefficient
    
    device_inc_tax = sum(d["quantity"] * d["unit_price_ex_tax"] * (1 + d["tax_rate"]) for d in devices)
    labor_inc_tax = sum(l["man_days"] * l["daily_rate_ex_tax"] * (1 + l["tax_rate"]) for l in labor)
    quote_inc_tax = (device_inc_tax + labor_inc_tax) * quote_coefficient
    
    # 纯成本
    public_cost = total_revenue_ex_tax * public_cost_ratio
    total_pure_costs = travel_printing + rental_car + public_cost
    
    # 利润与利润率
    profit_ex_tax = quote_ex_tax - total_revenue_ex_tax - total_pure_costs
    profit_margin = (profit_ex_tax / total_revenue_ex_tax * 100)
    
    # 多方案对比
    alternatives = []
    for coeff in [1.5, 1.6, 1.7]:
        q = total_revenue_ex_tax * coeff
        p = q - total_revenue_ex_tax - total_pure_costs
        m = (p / total_revenue_ex_tax * 100) if total_revenue_ex_tax > 0 else 0
        alternatives.append({
            "coefficient": coeff,
            "quote_ex_tax": round(q, 2),
            "profit": round(p, 2),
            "margin": round(m, 2)
        })
    
    return {
        "device_ex_tax": round(device_ex_tax, 2),
        "labor_ex_tax": round(labor_ex_tax, 2),
        "total_revenue_ex_tax": round(total_revenue_ex_tax, 2),
        "quote_ex_tax": round(quote_ex_tax, 2),
        "quote_inc_tax": round(quote_inc_tax, 2),
        "public_cost": round(public_cost, 2),
        "total_pure_costs": round(total_pure_costs, 2),
        "profit_ex_tax": round(profit_ex_tax, 2),
        "profit_margin": round(profit_margin, 2),
        "alternatives": alternatives
    }
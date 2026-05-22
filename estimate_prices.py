# 行业估计价格（不含税），当库中也查不到时使用
INDUSTRY_ESTIMATE_DEVICES = {
    ("充电桩", "60kW"): 15000,
    ("充电桩", "120kW"): 25000,
    ("储能电池", "100kWh"): 80000,
    ("储能电池", "200kWh"): 150000,
    ("光伏逆变器", "50kW"): 12000,
    ("光伏逆变器", "100kW"): 22000,
}

INDUSTRY_ESTIMATE_LABOR = {
    ("全国", "初级"): 300,
    ("全国", "中级"): 500,
    ("全国", "高级"): 800,
}

def get_device_estimate(name, model):
    return INDUSTRY_ESTIMATE_DEVICES.get((name, model), None)

def get_labor_estimate(region, skill):
    # 优先匹配全国
    if (region, skill) in INDUSTRY_ESTIMATE_LABOR:
        return INDUSTRY_ESTIMATE_LABOR[(region, skill)]
    return INDUSTRY_ESTIMATE_LABOR.get(("全国", skill), None)
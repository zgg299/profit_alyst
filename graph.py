from typing import TypedDict, List, Dict, Any, Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from llm_parser import parse_user_input
from price_enricher import enrich_devices, enrich_labor
from calculator import calculate_revenue_and_profit

class AgentState(TypedDict):
    user_input: str
    parsed: Dict[str, Any]
    devices_enriched: List[Dict]
    labor_enriched: List[Dict]
    calculation_result: Dict
    report_markdown: str
    needs_confirmation: bool
    missing_price_items: List[str]

def parse_node(state: AgentState) -> dict:
    parsed = parse_user_input(state["user_input"])
    return {"parsed": parsed}

def enrich_node(state: AgentState) -> dict:
    parsed = state["parsed"]
    region = parsed.get("region", "全国")
    devices = enrich_devices(parsed.get("devices", []), region)
    labor = enrich_labor(parsed.get("labor", []), region)
    
    missing = []
    for d in devices:
        if d["price_source"] in ["estimated", "missing"]:
            missing.append(f"{d['name']} {d['model']}")
    for l in labor:
        if l["price_source"] in ["estimated", "missing"]:
            missing.append(f"{l['skill_level']}人工")
    
    return {
        "devices_enriched": devices,
        "labor_enriched": labor,
        "needs_confirmation": len(missing) > 0,
        "missing_price_items": missing
    }

def calculate_node(state: AgentState) -> dict:
    parsed = state["parsed"]
    devices = state["devices_enriched"]
    labor = state["labor_enriched"]
    result = calculate_revenue_and_profit(
        devices=devices,
        labor=labor,
        travel_printing=parsed.get("travel_printing", 100000),
        rental_car=parsed.get("rental_car", 0),
        quote_coefficient=parsed.get("quote_coefficient", 1.6),
        public_cost_ratio=parsed.get("public_cost_ratio", 0.18)
    )
    return {"calculation_result": result}

def report_node(state: AgentState) -> dict:
    calc = state["calculation_result"]
    parsed = state["parsed"]
    devices = state["devices_enriched"]
    labor = state["labor_enriched"]
    
    if "error" in calc:
        return {"report_markdown": f"## 计算错误\n{calc['error']}"}
    
    report = f"""# 智慧场站成本收益评估报告

## 项目信息
- 项目名称：{parsed.get('project_name', '未命名')}
- 区域：{parsed.get('region', '全国')}
- 报价系数：{parsed.get('quote_coefficient', 1.6)}
- 公共成本比例：{parsed.get('public_cost_ratio', 0.18) * 100}%

## 设备清单
| 设备名称 | 型号 | 数量 | 不含税单价 | 价格来源 | 小计(元) |
|----------|------|------|------------|----------|----------|
"""
    for d in devices:
        subtotal = d["quantity"] * d["unit_price_ex_tax"]
        report += f"| {d['name']} | {d['model']} | {d['quantity']} | {d['unit_price_ex_tax']} | {d['price_source']} | {subtotal:.2f} |\n"
    
    report += "\n## 人工清单\n| 技能等级 | 人天数 | 日单价(元) | 价格来源 | 小计(元) |\n|----------|--------|------------|----------|----------|\n"
    for l in labor:
        subtotal = l["man_days"] * l["daily_rate_ex_tax"]
        report += f"| {l['skill_level']} | {l['man_days']} | {l['daily_rate_ex_tax']} | {l['price_source']} | {subtotal:.2f} |\n"
    
    report += f"""
## 测算结果
- 不含税总收入（设备+人工）：{calc['total_revenue_ex_tax']} 元
- 不含税报价：{calc['quote_ex_tax']} 元
- 含税报价：{calc['quote_inc_tax']} 元
- 纯成本总和：{calc['total_pure_costs']} 元
  - 差旅印刷费：{parsed.get('travel_printing', 0)} 元
  - 租车费：{parsed.get('rental_car', 0)} 元
  - 公共成本：{calc['public_cost']} 元
- **实际利润：{calc['profit_ex_tax']} 元**
- **利润率：{calc['profit_margin']}%**

## 多方案对比
| 报价系数 | 不含税报价(元) | 利润(元) | 利润率(%) |
|----------|----------------|----------|-----------|
"""
    for alt in calc['alternatives']:
        report += f"| {alt['coefficient']} | {alt['quote_ex_tax']} | {alt['profit']} | {alt['margin']} |\n"
    
    report += "\n## 风险提示\n"
    margin = calc['profit_margin']
    if margin < 5:
        report += "- ⚠️ **利润率过低（<5%）**，建议提高报价系数或压缩纯成本\n"
    elif margin > 30:
        report += "- ⚠️ **利润率异常偏高（>30%）**，可能影响中标，请核实报价系数\n"
    else:
        report += "- ✅ 利润率处于合理区间（5%-30%）\n"
    
    has_estimated = any(d['price_source'] in ['estimated', 'missing'] for d in devices) or \
                    any(l['price_source'] in ['estimated', 'missing'] for l in labor)
    if has_estimated:
        report += "- ⚠️ 部分设备/人工使用了行业估计价格或缺失，建议核实后重新测算\n"
    
    report += "\n*本报告由AI智能体自动生成，仅供参考*"
    
    return {"report_markdown": report}

# 构建图
# 构建图
builder = StateGraph(AgentState)
builder.add_node("parse", parse_node)
builder.add_node("enrich", enrich_node)
builder.add_node("calculate", calculate_node)
builder.add_node("report", report_node)

builder.set_entry_point("parse")
builder.add_edge("parse", "enrich")
builder.add_edge("enrich", "calculate")
builder.add_edge("calculate", "report")
builder.add_edge("report", END)

# 编译图（不使用 checkpoint）
# from langgraph.checkpoint.memory import MemorySaver
# memory = MemorySaver()
graph = builder.compile()  # 直接编译，不加 checkpointer
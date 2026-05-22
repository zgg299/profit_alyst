import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 获取 API Key
api_key = os.getenv("DEEPSEEK_API_KEY")

# 配置 DeepSeek 客户端
if api_key:
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )
    print("✅ DeepSeek API 已配置")
else:
    print("⚠️ 未找到 DEEPSEEK_API_KEY，将使用模拟模式")
    client = None

SYSTEM_PROMPT = """
你是一个智慧场站项目成本助手。从用户自然语言中提取以下信息，输出严格JSON格式，不要有其他文字。

字段说明：
- project_name: 字符串，提取项目名称，若没有则生成"未命名项目"
- region: 字符串，提取省市，没有则"全国"
- devices: 列表，每个元素包含 {name, model, quantity, unit_price_ex_tax_provided}，若用户未提供单价则此字段为null
- labor: 列表，每个元素包含 {skill_level, man_days, daily_rate_ex_tax_provided}，若未提供单价则为null
- travel_printing: 浮点数，用户提到的差旅印刷费总额，没有则100000
- rental_car: 浮点数，租车费，没有则0
- quote_coefficient: 浮点数，报价系数，没有则1.6
- public_cost_ratio: 浮点数，公共成本比例，没有则0.18

示例输入："在西藏建站，用10台120kW充电桩，每台2.5万，高级工20天，中级30天，差旅10万，报价系数1.65"
示例输出：
{"project_name":"西藏充电站","region":"西藏","devices":[{"name":"充电桩","model":"120kW","quantity":10,"unit_price_ex_tax_provided":25000}],"labor":[{"skill_level":"高级","man_days":20,"daily_rate_ex_tax_provided":null},{"skill_level":"中级","man_days":30,"daily_rate_ex_tax_provided":null}],"travel_printing":100000,"rental_car":0,"quote_coefficient":1.65,"public_cost_ratio":0.18}
"""

def parse_user_input(user_text: str) -> dict:
    """使用 DeepSeek 解析用户输入"""
    
    # 如果没有 API Key，使用模拟模式
    if not api_key or not client:
        print("⚠️ 使用模拟模式解析")
        return _mock_parse(user_text)
    
    try:
        print("🤖 正在调用 DeepSeek 解析...")
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        content = response.choices[0].message.content
        result = json.loads(content)
        print(f"✅ DeepSeek 解析完成")
        return result
    except Exception as e:
        print(f"❌ DeepSeek 解析失败: {e}")
        print("使用模拟模式作为备选")
        return _mock_parse(user_text)

def _mock_parse(user_text: str) -> dict:
    """模拟解析（当 API 不可用时）"""
    print("📝 使用模拟解析（请提供真实的 DeepSeek API Key）")
    return {
        "project_name": "测试项目",
        "region": "全国",
        "devices": [
            {"name": "充电桩", "model": "120kW", "quantity": 10, "unit_price_ex_tax_provided": 25000}
        ],
        "labor": [
            {"skill_level": "高级", "man_days": 20, "daily_rate_ex_tax_provided": None},
            {"skill_level": "中级", "man_days": 30, "daily_rate_ex_tax_provided": None}
        ],
        "travel_printing": 100000,
        "rental_car": 0,
        "quote_coefficient": 1.65,
        "public_cost_ratio": 0.18
    }
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "cost_agent.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 设备表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY,
            name TEXT,
            model TEXT,
            unit_price_ex_tax REAL,
            tax_rate REAL DEFAULT 0.13,
            updated_at TEXT
        )
    ''')
    
    # 人工表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS labor (
            id INTEGER PRIMARY KEY,
            region TEXT,
            skill_level TEXT,
            daily_rate_ex_tax REAL,
            tax_rate REAL DEFAULT 0.06
        )
    ''')
    
    # 插入示例数据
    cursor.execute("SELECT COUNT(*) FROM devices")
    if cursor.fetchone()[0] == 0:
        sample_devices = [
            ("充电桩", "60kW", 15000),
            ("充电桩", "120kW", 25000),
            ("储能电池", "100kWh", 80000),
            ("储能电池", "200kWh", 150000),
            ("光伏逆变器", "50kW", 12000),
            ("光伏逆变器", "100kW", 22000),
        ]
        for name, model, price in sample_devices:
            cursor.execute(
                "INSERT INTO devices (name, model, unit_price_ex_tax, updated_at) VALUES (?,?,?,datetime('now'))",
                (name, model, price)
            )
    
    cursor.execute("SELECT COUNT(*) FROM labor")
    if cursor.fetchone()[0] == 0:
        sample_labor = [
            ("全国", "初级", 300),
            ("全国", "中级", 500),
            ("全国", "高级", 800),
            ("西藏", "中级", 650),
            ("西藏", "高级", 1000),
            ("新疆", "中级", 620),
            ("新疆", "高级", 950),
        ]
        for region, skill, rate in sample_labor:
            cursor.execute(
                "INSERT INTO labor (region, skill_level, daily_rate_ex_tax) VALUES (?,?,?)",
                (region, skill, rate)
            )
    
    conn.commit()
    conn.close()
    print("数据库初始化完成！")

if __name__ == "__main__":
    init_db()
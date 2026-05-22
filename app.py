import chainlit as cl
from graph import graph, AgentState
from typing import Union

@cl.on_chat_start
async def start():
    await cl.Message(
        content="""欢迎使用 **睿算·智慧场站造价智能体**！

请描述您的项目，例如：

> 在西藏建一个充电站，用10台120kW充电桩，每台2.5万，高级工20天，中级30天，差旅10万，报价系数1.65，公共成本比例18%

我会为您生成完整的成本收益评估报告。"""
    ).send()

@cl.on_message
async def main(message: Union[str, cl.Message]):
    user_input = message if isinstance(message, str) else message.content
    
    initial_state = {
        "user_input": user_input,
        "parsed": {},
        "devices_enriched": [],
        "labor_enriched": [],
        "calculation_result": {},
        "report_markdown": "",
        "needs_confirmation": False,
        "missing_price_items": []
    }
    
    # 发送处理中提示（不保存返回值，因为版本可能不兼容）
    await cl.Message(content="正在分析您的项目...").send()
    
    try:
        final_state = None
        for event in graph.stream(initial_state):
            if "report" in event:
                final_state = event["report"]
        
        if final_state and final_state.get("report_markdown"):
            # 直接发送新消息，而不是更新旧消息
            await cl.Message(content=final_state["report_markdown"]).send()
        else:
            await cl.Message(content="抱歉，处理过程中出现错误，请稍后重试。").send()
            
    except Exception as e:
        await cl.Message(content=f"处理出错：{str(e)}\n\n请检查输入格式是否正确。").send()

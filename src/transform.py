from typing import List, Dict
import tiktoken

def transform_to_prompt(data: List[Dict]) -> str:
    """Transform raw data into LLM prompt."""
    if not data:
        return ""

    prompt = """请分析以下投资相关信息，并按照JSON格式输出总结：

{
  "market_overview": "市场整体情况概述",
  "key_events": ["重要事件1", "重要事件2"],
  "sector_analysis": {
    "行业名称": "该行业的分析"
  },
  "investment_opportunities": ["机会1", "机会2"],
  "risks": ["风险1", "风险2"]
}

数据如下：

"""

    for item in data:
        prompt += f"\n消息内容: {item['message_text']}\n"
        prompt += f"时间: {item['message_tcreate']}\n"
        if item.get('channel_name'):
            prompt += f"频道: {item['channel_name']}\n"
        if item.get('keyword_name'):
            prompt += f"关键词: {item['keyword_name']}\n"
        prompt += "-" * 50 + "\n"

    return prompt

def count_tokens(text: str, model: str = "gpt-4") -> int:
    """Count tokens in text."""
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

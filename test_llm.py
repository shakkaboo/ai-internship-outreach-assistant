from llm_provider import LLMProvider

llm = LLMProvider()

try:
    response = llm.generate_text('Return only this JSON: {"status": "working"}')
    print(response)
except Exception as e:
    print("LLM failed:")
    print(e)


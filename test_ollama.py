from llm_provider import LLMProvider

llm = LLMProvider()

response = llm.generate_text(
    'Return only this JSON: {"status": "local working"}'
)

print(response)

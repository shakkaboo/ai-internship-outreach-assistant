from llm_provider import list_available_gemini_models

models = list_available_gemini_models()

print("Available Gemini models:")
for model in models:
    print(model)

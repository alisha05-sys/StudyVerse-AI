from services.ai_service import test_gemini

try:
    response = test_gemini()

    print("\nGemini Response:\n")
    print(response)

except Exception as e:
    print(e)
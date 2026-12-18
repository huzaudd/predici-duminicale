from langchain.chat_models import init_chat_model

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

model = init_chat_model(
    model="gemini-3-flash-preview",
    model_provider="google_genai",
    api_key=GOOGLE_API_KEY,
)

question = input('What is your question?: ')
response = model.invoke(question)
response_str = print(response.content[0]['text'])
print(response_str)
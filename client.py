from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:11434/v1",
    api_key = "ollama"
)


completion = client.chat.completions.create(
    model = "qwen2.5:0.5b",
    messages=[
        {"role": "system","content": "you are a virtual assistant named javis skilled in general task like alexa and google cloud"},
        {"role": "user","content": "what is coding"}
    ]
)

print(completion.choices[0].message.content)
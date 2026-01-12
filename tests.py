import openai

openai.api_key = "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"

response = openai.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role":"user", "content":"Hello world"}]
)
print(response.choices[0].message.content)
response = openai.images.generate(
    model="gpt-image-1",
    prompt="Wireframe of a homepage, minimalistic, grayscale",
    size="1024x1024"
)
image_url = response.data[0].url
print(image_url)
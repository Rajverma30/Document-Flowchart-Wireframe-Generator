import openai
import os


# Example: simple completion request
openai.api_key = "YOUR_API_KEY"

response = openai.Completion.create(
    model="text-davinci-003",
    prompt="Hello, world!",
    max_tokens=50
)

print(response.choices[0].text.strip())

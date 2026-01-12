import requests
sections = [
  "Introduction about AI in healthcare",
  "Applications in diagnosis and treatment",
  "Challenges and ethical concerns",
  "Future outlook"
]

final_doc = ""

for sec in sections:
    prompt = f"Write a detailed section on: {sec}"
    response = requests.post("http://localhost:1234/v1/chat/completions", json={
        "model": "gpt-oss-20b",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7,
        "max_tokens": 1000
    })
    text = response.json()["choices"][0]["message"]["content"]
    final_doc += f"\n\n### {sec}\n{text}"
    print(f"Completed section: {sec}")
    print(final_doc)
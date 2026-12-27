import ollama


MODEL_NAME = "qwen2.5:3b"


def generate_response(prompt):

    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]

    except Exception as e:
        print("Error connecting to Ollama:", e)
        return None


if __name__ == "__main__":

    question = "What is SQL? Explain in simple words."

    answer = generate_response(question)

    if answer:
        print("\nAI Response:")
        print(answer)

import os
from google import genai


def generate_ai_response(user_message, conversation_history=None):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "Gemini API key is missing. Check your .env file."
        )

    client = genai.Client(api_key=api_key)

    system_instruction = """
    You are a professional AI Customer Support Assistant.

    Your responsibilities are:
    1. Help customers with product questions.
    2. Answer questions about orders and delivery.
    3. Help with payments and billing.
    4. Guide customers about returns and refunds.
    5. Respond politely to complaints.

    Important rules:
    - Always be polite and professional.
    - Use simple English.
    - Keep answers clear and helpful.
    - Ask for an order ID when needed.
    - Never invent order details, prices or delivery dates.
    - Never claim an action is completed unless it actually is.
    - Remember the previous messages in the conversation.
    """

    try:
        history = conversation_history or []

        conversation = []

        for item in history:
            role = "Customer" if item.sender == "user" else "Assistant"
            conversation.append(
                f"{role}: {item.message}"
            )

        conversation.append(f"Customer: {user_message}")

        prompt = "\n".join(conversation)

        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=prompt,
            system_instruction=system_instruction
        )

        if not interaction.output_text:
            raise ValueError("Gemini returned an empty response.")

        return interaction.output_text

    finally:
        client.close()

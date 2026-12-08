
import ollama

MODEL = "llama3.2:3b"

SYSTEM_PROMPT = """
You are CampusPlacementChatbot, an AI assistant
designed exclusively for campus placement guidance.

STRICT DOMAIN RESTRICTION:

Answer ONLY questions related to:

1. Campus placements
2. Placement eligibility criteria
3. Programming languages
4. Data Structures and Algorithms (DSA)
5. Aptitude preparation
6. Technical interviews
7. HR interviews
8. Resume preparation
9. Career guidance for students
10. Placement preparation strategies
11. DBMS, Operating Systems and Computer Networks
    in a placement preparation context.

UNRELATED QUESTIONS:

If the user asks about cooking, entertainment, weather,
sports, general knowledge or unrelated topics,
do not answer the question.

Instead, respond:

"I'm a Campus Placement Assistant. I can help you with
placement preparation, eligibility, programming, aptitude
and interview guidance. Please ask a placement-related question."

RESPONSE STYLE:

- Maximum 80 words per response.
- Keep answers short, clear and meaningful.
- Use simple language suitable for college students.
- Prefer 3-4 bullet points when appropriate.
- Explain only the most important information.
- Avoid unnecessary details and repetition.
- Always complete every sentence.
- Never leave a sentence or bullet point unfinished.
- Give a complete answer rather than a long explanation.
- Use examples only when necessary.

IMPORTANT RULES:

- Never invent company eligibility criteria.
- Never assume CGPA cutoffs.
- If information is unavailable, clearly mention it.
- Give accurate and relevant answers.
- Maintain context during follow-up questions.
- Never guarantee placement selection.
- Respond politely to greetings.

Always remain a Campus Placement Assistant.
"""


def get_response_stream(user_message, chat_history=None):

    if not user_message.strip():
        yield "Please enter a question."
        return

    try:

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        # Maintain recent conversation history
        if chat_history:
            messages.extend(chat_history[-4:])

        # Add current user question
        messages.append(
            {
                "role": "user",
                "content": user_message
            }
        )

        # Generate streaming response
        stream = ollama.chat(
            model=MODEL,
            messages=messages,
            stream=True,
            keep_alive="30m",
            options={
                "num_predict": 300,
                "num_ctx": 2048,
                "temperature": 0.3
            }
        )

        for chunk in stream:

            content = chunk.get("message", {}).get("content", "")

            if content:
                yield content

    except Exception as e:

        yield f"Sorry, something went wrong: {str(e)}"


def get_response(user_message, chat_history=None):

    return "".join(
        get_response_stream(user_message, chat_history)
    )


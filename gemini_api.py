import time
import re
from google.api_core.exceptions import ResourceExhausted
import google.generativeai as genai

genai.configure(api_key="AIzaSyDbY-snVuxJ0xuXj1IMTdjaCNKpbkiQn6Y")
MAX_TOKENS = 8000  # Gemini free tier input limit

def truncate_text(text, max_chars=MAX_TOKENS * 4):  # ~4 chars per token
    return text[:max_chars]

def generate_quiz_from_text(text):
    prompt = (
        "You are an expert quiz generator. Based strictly on the following document text, "
        "create a 10-question multiple-choice quiz. Do not invent any questions that are not directly supported by the content. "
        "Each question must:\n"
        "- Be answerable using the text\n"
        "- Include four options labeled A to D\n"
        "- End with a line like 'Answer: B'\n\n"
        f"Document Text:\n{truncate_text(text)}"
    )

    model = genai.GenerativeModel('models/gemini-2.5-pro')

    for attempt in range(3):
        try:
            response = model.generate_content(prompt)
            return parse_quiz(response.text)
        except ResourceExhausted:
            print("Quota exceeded. Retrying in 20 seconds...")
            time.sleep(20)

    return [{
        "question": "Quiz generation failed due to API quota limits.",
        "options": ["A) Retry later", "B) Use smaller input", "C) Upgrade plan", "D) Use fallback"],
        "answer": "A"
    }]

def parse_quiz(text):
    quiz = []
    blocks = text.strip().split('\n\n')

    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) < 3:
            continue

        question = lines[0].strip()
        options = []
        answer = None

        for line in lines[1:]:
            line = line.strip()
            if line.lower().startswith("answer"):
                match = re.search(r'answer\s*[:\-]?\s*([A-D])', line, re.IGNORECASE)
                if match:
                    answer = match.group(1).upper()
                else:
                    answer = line.split(':')[-1].strip()
            else:
                options.append(line)

        if len(options) == 4 and answer:
            quiz.append({
                'question': question,
                'options': options,
                'answer': answer
            })

    return quiz

def evaluate_answers(quiz, answers):
    score = 0
    feedback = []

    for i, q in enumerate(quiz):
        user_answer = answers.get(f'q{i}', '')
        correct = q['answer']
        if user_answer == correct:
            score += 1
        feedback.append({
            'question': q['question'],
            'correct': correct,
            'user': user_answer
        })

    return score, feedback


from flask import Flask, render_template, request, redirect, url_for, session
import gemini_api  # your Gemini logic with retry and truncation

app = Flask(__name__)
app.secret_key = 'AIzaSyDbY-snVuxJ0xuXj1IMTdjaCNKpbkiQn6Y'

@app.route('/')
def home():
    return redirect(url_for('start_quiz'))

import fitz  # PyMuPDF

@app.route('/start', methods=['GET', 'POST'])
def start_quiz():
    if request.method == 'POST':
        file = request.files.get('file')
        if not file:
            return "No file uploaded", 400

        # ✅ Extract text from PDF
        try:
            doc = fitz.open(stream=file.read(), filetype="pdf")
            text = ""
            for page in doc:
                text += page.get_text()
        except Exception as e:
            return f"Failed to read PDF: {e}", 500

        print("Uploaded text preview:\n", text[:500])  # ✅ Confirm it's readable

        quiz = gemini_api.generate_quiz_from_text(text)
        session['quiz'] = quiz
        session['answers'] = {}

        if quiz and "Quiz generation failed" in quiz[0]['question']:
            return render_template('error.html', message="Gemini API quota exceeded. Please try again later.")

        return redirect(url_for('question', qid=0))

    return render_template('upload.html')

@app.route('/question/<int:qid>', methods=['GET', 'POST'])
def question(qid):
    quiz = session.get('quiz', [])
    answers = session.get('answers', {})

    if request.method == 'POST':
        selected = request.form.get('answer')
        answers[f'q{qid}'] = selected
        session['answers'] = answers

        if 'next' in request.form:
            return redirect(url_for('question', qid=qid + 1))
        elif 'prev' in request.form:
            return redirect(url_for('question', qid=qid - 1))
        elif 'submit' in request.form:
            score, feedback = gemini_api.evaluate_answers(quiz, answers)
            session['score'] = score
            session['feedback'] = feedback

            # ✅ Store score in dashboard history
            history = session.get('history', [])
            history.append(score)
            session['history'] = history

            return redirect(url_for('result'))

    return render_template('question.html', question=quiz[qid], qid=qid, total=len(quiz), selected=answers.get(f'q{qid}', ''))

@app.route('/result')
def result():
    score = session.get('score', 0)
    feedback = session.get('feedback', [])
    return render_template('result.html', score=score, feedback=feedback)

@app.route('/dashboard')
def dashboard():
    history = session.get('history', [])
    return render_template('dashboard.html', history=history)

# ✅ Start the Flask server
if __name__ == "__main__":
    app.run(debug=True)


import os
import google.generativeai as genai
from flask import Flask, render_template, request, Response

# IMPORTANT: Replace "YOUR_GEMINI_API_KEY" with your actual Gemini API key.
# It is recommended to use environment variables for keys in production.
GEMINI_API_KEY = "AIzaSyA92zLStDIlvz6P4nRNGy57ycgRRqtvRM4"
genai.configure(api_key=GEMINI_API_KEY)

# Initialize Flask app
app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    """
    Main route to handle form submission and question paper generation.
    """
    question_paper = None
    error_message = None

    if request.method == 'POST':
        try:
            topic = request.form['topic']
            # Get the lists of num_questions and marks
            num_questions_list = request.form.getlist('num_questions[]')
            marks_list = request.form.getlist('marks[]')
            
            # Build the prompt structure and calculate total marks
            structure_parts = []
            total_marks = 0
            for i in range(len(num_questions_list)):
                num_q_str = num_questions_list[i]
                marks_str = marks_list[i]

                # Handle empty strings from dynamic form
                if not num_q_str or not marks_str:
                    continue

                num_q = int(num_q_str)
                marks = int(marks_str)
                
                # Check for invalid input
                if num_q <= 0 or marks <= 0:
                    raise ValueError("Number of questions and marks must be positive integers.")
                
                structure_parts.append(f"{num_q} questions of {marks} marks each")
                total_marks += num_q * marks
            
            if not structure_parts:
                raise ValueError("Please add at least one row for questions and marks.")
                
            structure_string = ", ".join(structure_parts)
            
            # Construct a detailed prompt for the Gemini API
            prompt = f"""
            Generate a question paper on the following topic with the specified details.
            
            Topic: {topic}
            Total Marks: {total_marks}
            Structure: {structure_string}
            
            Format the output as a numbered list of questions. Ensure each question's marks are clearly indicated at the end of the question, for example: (10 marks)
            Do not include any additional text, titles, or explanations before or after the questions.
            """
            
            # Use the Gemini 1.5 Flash model for fast content generation
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            # Generate content using the prompt
            response = model.generate_content(prompt)
            
            # Extract the generated text from the response
            question_paper = response.text

        except Exception as e:
            # Catch and display any errors
            error_message = f"An error occurred: {e}"

    return render_template('index.html', question_paper=question_paper, error_message=error_message)

@app.route('/download', methods=['POST'])
def download():
    """
    Handles the download of the generated question paper.
    """
    question_paper = request.form.get('question_paper')
    if not question_paper:
        return "No question paper to download.", 400

    # Create a simple plain text response with a download header
    response = Response(question_paper, mimetype="text/plain")
    response.headers["Content-Disposition"] = "attachment; filename=question_paper.txt"
    return response

if __name__ == '__main__':
    # Run the Flask application
    app.run(debug=True)

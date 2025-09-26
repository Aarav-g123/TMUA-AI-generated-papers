import os
import openai
from dotenv import load_dotenv
import json

def main():
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        raise ValueError("ERROR: API key not found. Please check your .env file.")
    
    client = openai.OpenAI(api_key=api_key)
    print("✅ API key loaded successfully.\n")
    
    system_prompt = """You are an expert exam writer for the Test of Mathematics for University Admission (TMUA). Your task is to create questions that are accurate, match the style and difficulty of the real exam, and include a clear, step-by-step solution. The questions must be mathematically precise."""
    
    user_prompt = """Please generate one TMUA Part 1 multiple-choice question on the topic of algebra. The question should have 5 options (A-E). Format the output as a JSON object with the following keys:
    - "question": the question stem
    - "options": a dictionary with keys A, B, C, D, E
    - "correct_answer": the correct option key (e.g., "B")
    - "solution": a step-by-step explanation
    
    Question:"""
    
    print("🔄 Generating a TMUA question...")
    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7  
        )

        response_content = response.choices[0].message.content
        
        try:
            question_data = json.loads(response_content)
            print("✅ Question generated successfully!\n")
            print(f"QUESTION: {question_data['question']}\n")
            for key, value in question_data['options'].items():
                print(f"{key}: {value}")
            print(f"\nCORRECT ANSWER: {question_data['correct_answer']}")
            print(f"\nSOLUTION: {question_data['solution']}")
            
        except json.JSONDecodeError:
            print("⚠️  Response was not in JSON format. Raw output:\n")
            print(response_content)
            
    except openai.APIError as e:
        print(f"OpenAI API returned an error: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
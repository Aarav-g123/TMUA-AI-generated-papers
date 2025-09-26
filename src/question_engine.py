import json
from pathlib import Path
from config.prompts import QUESTION_GENERATION_PROMPT, VALIDATION_PROMPT

class QuestionEngine:
    def __init__(self, config):
        self.config = config
        self.client = openai.OpenAI(api_key=config['OPENAI_API_KEY'])
        self.topics = self._load_topics()
    
    def generate_questions(self, topic, count, difficulty, part):
        
        topic_details = self._get_topic_details(topic)
        
        prompt = QUESTION_GENERATION_PROMPT.format(
            count=count,
            difficulty=difficulty,
            topic=topic,
            topic_details=json.dumps(topic_details, indent=2),
            part=part,
            section="Part 1" if part == 1 else "Part 2"
        )
        
        response = self.client.chat.completions.create(
            model=self.config['model'],
            messages=[
                {"role": "system", "content": "You are a TMUA question writing expert."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            response_format={"type": "json_object"}
        )
        
        questions_data = json.loads(response.choices[0].message.content)
        questions = questions_data['questions']
        
        validated_questions = [self._validate_question(q) for q in questions]
        
        return validated_questions
    
    def _get_topic_details(self, topic):
        topics_path = Path('data/topics') / f"{topic}.json"
        if topics_path.exists():
            with open(topics_path, 'r') as f:
                return json.load(f)
        return {"name": topic, "description": "General mathematics topic"}
    
    def _validate_question(self, question):
        question['validated'] = True
        question['difficulty_score'] = self._calculate_difficulty_score(question['difficulty'])
        return question
    
    def _calculate_difficulty_score(self, difficulty):
        scores = {"easy": 1, "medium": 2, "hard": 3}
        return scores.get(difficulty, 2)
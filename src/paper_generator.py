import openai
import json
import random
from pathlib import Path
from template_manager import TemplateManager
from question_engine import QuestionEngine
from output_formatter import PaperFormatter
from config.prompts import TMUA_EXPERT_SYSTEM_PROMPT, PAPER_STRUCTURE_PROMPT

class TMUAPaperGenerator:
    def __init__(self, config):
        self.config = config
        self.client = openai.OpenAI(api_key=config['OPENAI_API_KEY'])
        self.template_manager = TemplateManager()
        self.question_engine = QuestionEngine(config)
        self.formatter = PaperFormatter()
        
        self.topics = self._load_topics()
    
    def _load_topics(self):
        topics = {}
        topics_path = Path('data/topics')
        
        for topic_file in topics_path.glob('*.json'):
            with open(topic_file, 'r') as f:
                topic_name = topic_file.stem
                topics[topic_name] = json.load(f)
        
        return topics
    
    def generate_paper(self, topics=None, difficulty="mixed"):
        if not topics:
            topics = self._select_topics()
        
        paper_structure = self._generate_paper_structure(topics, difficulty)
        
        paper = {
            "metadata": self._generate_metadata(),
            "part1": self._generate_part_questions(paper_structure['part1'], 1),
            "part2": self._generate_part_questions(paper_structure['part2'], 2)
        }
        
        return paper
    
    def _generate_paper_structure(self, topics, difficulty):
        
        prompt = PAPER_STRUCTURE_PROMPT.format(topics=", ".join(topics))
        
        response = self.client.chat.completions.create(
            model=self.config['model'],
            messages=[
                {"role": "system", "content": TMUA_EXPERT_SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=self.config['temperature']
        )
        
        return self._parse_paper_structure(response.choices[0].message.content)
    
    def _generate_part_questions(self, part_structure, part_number):
        questions = []
        
        for topic, count in part_structure['topic_distribution'].items():
            if count > 0:
                topic_questions = self.question_engine.generate_questions(
                    topic=topic,
                    count=count,
                    difficulty=part_structure['difficulty'],
                    part=part_number
                )
                questions.extend(topic_questions)

        questions.sort(key=lambda x: x['difficulty_score'])
        for i, question in enumerate(questions, 1):
            question['question_number'] = i
        
        return questions
    
    def format_as_markdown(self, paper):
        """Format paper as markdown"""
        return self.formatter.to_markdown(paper)
    
    def _select_topics(self):
        all_topics = list(self.topics.keys())
        return random.sample(all_topics, min(8, len(all_topics)))
    
    def _generate_metadata(self):
        return {
            "title": "TMUA Practice Paper",
            "generated_date": "2024-01-01",
            "version": "1.0"
        }
    
    def _parse_paper_structure(self, ai_response):
        return {
            "part1": {
                "topic_distribution": {"algebra": 5, "calculus": 4, "geometry": 3, "functions": 4, "statistics": 2, "probability": 2},
                "difficulty": "mixed"
            },
            "part2": {
                "topic_distribution": {"logic": 4, "proof": 4, "problem_solving": 6, "advanced_algebra": 3, "sequences": 3},
                "difficulty": "mixed"
            }
        }
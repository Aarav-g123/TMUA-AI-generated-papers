import json
from pathlib import Path

def load_config():
    config_path = Path('config/config.json')
    
    if not config_path.exists():
        template_path = Path('config/config_template.json')
        if template_path.exists():
            raise FileNotFoundError(
                "Please copy config/config_template.json to config/config.json "
                "and add your OpenAI API key"
            )
        else:
            raise FileNotFoundError("Configuration file not found")
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    required_fields = ['OPENAI_API_KEY']
    for field in required_fields:
        if field not in config or config[field] == "your-api-key-here":
            raise ValueError(f"Please set {field} in config.json")
    
    return config
import argparse
from paper_generator import TMUAPaperGenerator
from utils.config_loader import load_config
import json
import os

def main():
    parser = argparse.ArgumentParser(description="Generate TMUA practice papers")
    parser.add_argument("--count", "-c", type=int, default=1, help="Number of papers to generate")
    parser.add_argument("--output", "-o", type=str, default="outputs", help="Output directory")
    parser.add_argument("--topics", "-t", type=str, nargs="+", help="Specific topics to include")
    parser.add_argument("--difficulty", "-d", type=str, choices=["easy", "medium", "hard", "mixed"], default="mixed")
    
    args = parser.parse_args()

    config = load_config()

    generator = TMUAPaperGenerator(config)
    
    # Generate papers
    for i in range(args.count):
        print(f"Generating paper {i+1}...")
        
        paper = generator.generate_paper(
            topics=args.topics,
            difficulty=args.difficulty
        )
        
        # Save paper
        output_file = os.path.join(args.output, f"tmua_paper_{i+1}.json")
        os.makedirs(args.output, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(paper, f, indent=2)
        
        print(f"Paper saved to {output_file}")
        
        #generate markdown version
        md_output = generator.format_as_markdown(paper)
        md_file = output_file.replace('.json', '.md')
        
        with open(md_file, 'w') as f:
            f.write(md_output)
        
        print(f"Markdown version saved to {md_file}")

if __name__ == "__main__":
    main()
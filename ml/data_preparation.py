#!/usr/bin/env python3
"""
Data Preparation Script for Study Buddy

This script helps prepare training data from various educational sources
for fine-tuning the Study Buddy LLM.
"""

import os
import json
import csv
import argparse
from pathlib import Path
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
import PyPDF2
import docx
from PIL import Image
import pytesseract

class DataPreparator:
    def __init__(self, output_dir: str = "data/training"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def process_text_files(self, input_dir: str) -> List[Dict]:
        """Process text files and create training examples"""
        input_path = Path(input_dir)
        examples = []
        
        for txt_file in input_path.glob("*.txt"):
            with open(txt_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                
            # Split into chunks if content is too long
            chunks = self._split_text(content, max_length=1000)
            
            for i, chunk in enumerate(chunks):
                example = {
                    "content": chunk,
                    "source": str(txt_file),
                    "chunk_id": i,
                    "task": "explanation",
                    "subject": self._infer_subject(chunk)
                }
                examples.append(example)
        
        return examples
    
    def process_pdf_files(self, input_dir: str) -> List[Dict]:
        """Process PDF files and extract educational content"""
        input_path = Path(input_dir)
        examples = []
        
        for pdf_file in input_path.glob("*.pdf"):
            try:
                with open(pdf_file, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    text = ""
                    
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
                
                # Clean and split text
                cleaned_text = self._clean_text(text)
                chunks = self._split_text(cleaned_text, max_length=800)
                
                for i, chunk in enumerate(chunks):
                    if len(chunk.strip()) > 100:  # Only keep substantial chunks
                        example = {
                            "content": chunk,
                            "source": str(pdf_file),
                            "chunk_id": i,
                            "task": "explanation",
                            "subject": self._infer_subject(chunk)
                        }
                        examples.append(example)
                        
            except Exception as e:
                print(f"Error processing {pdf_file}: {e}")
        
        return examples
    
    def create_qa_pairs(self, content: str, subject: str = "general") -> List[Dict]:
        """Create question-answer pairs from content"""
        qa_pairs = []
        
        # Simple heuristics for generating Q&A pairs
        sentences = content.split('.')
        key_sentences = [s.strip() for s in sentences if len(s.strip()) > 50]
        
        for sentence in key_sentences[:3]:  # Limit to first 3 key sentences
            # Generate different types of questions
            questions = self._generate_questions_from_sentence(sentence, subject)
            qa_pairs.extend(questions)
        
        return qa_pairs
    
    def _generate_questions_from_sentence(self, sentence: str, subject: str) -> List[Dict]:
        """Generate questions from a sentence"""
        questions = []
        
        # What is... questions
        if any(keyword in sentence.lower() for keyword in ['is', 'are', 'means', 'refers to']):
            question = f"What {sentence.lower().split('is', 1)[0].strip()} about in {subject}?"
            questions.append({
                "question": question,
                "answer": sentence,
                "type": "short_answer",
                "difficulty": "medium"
            })
        
        # How does... questions
        if any(keyword in sentence.lower() for keyword in ['process', 'works', 'functions']):
            question = f"How does this process work in {subject}?"
            questions.append({
                "question": question,
                "answer": sentence,
                "type": "short_answer",
                "difficulty": "medium"
            })
        
        # Why is... questions
        if any(keyword in sentence.lower() for keyword in ['because', 'due to', 'reason']):
            question = f"Why is this important in {subject}?"
            questions.append({
                "question": question,
                "answer": sentence,
                "type": "short_answer",
                "difficulty": "medium"
            })
        
        return questions
    
    def create_explanation_examples(self, examples: List[Dict]) -> List[Dict]:
        """Create explanation training examples"""
        explanation_examples = []
        
        for example in examples:
            content = example["content"]
            subject = example.get("subject", "general")
            
            # Create a simplified explanation
            explanation = self._create_simple_explanation(content, subject)
            
            explanation_example = {
                "content": content,
                "task": "explanation",
                "explanation": explanation,
                "subject": subject,
                "source": example.get("source", "unknown")
            }
            
            explanation_examples.append(explanation_example)
        
        return explanation_examples
    
    def _create_simple_explanation(self, content: str, subject: str) -> str:
        """Create a simplified explanation of content"""
        # This is a basic heuristic approach
        # In a real implementation, you might use another LLM to generate explanations
        
        simplified = content
        
        # Basic simplification rules
        replacements = {
            "utilize": "use",
            "demonstrate": "show",
            "consequently": "so",
            "furthermore": "also",
            "therefore": "so",
            "however": "but",
            "nevertheless": "still",
            "subsequently": "then"
        }
        
        for formal, simple in replacements.items():
            simplified = simplified.replace(formal, simple)
        
        # Add context
        explanation = f"In {subject}, {simplified.lower()}"
        
        return explanation
    
    def _split_text(self, text: str, max_length: int = 1000) -> List[str]:
        """Split text into smaller chunks"""
        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0
        
        for word in words:
            if current_length + len(word) + 1 > max_length and current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_length = len(word)
            else:
                current_chunk.append(word)
                current_length += len(word) + 1
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text"""
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove common PDF artifacts
        text = text.replace('\n', ' ')
        text = text.replace('\t', ' ')
        
        # Remove page numbers and headers (basic heuristic)
        lines = text.split('.')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            # Skip very short lines (likely headers/footers)
            if len(line) > 10 and not line.isdigit():
                cleaned_lines.append(line)
        
        return '. '.join(cleaned_lines)
    
    def _infer_subject(self, content: str) -> str:
        """Infer subject from content"""
        content_lower = content.lower()
        
        subjects = {
            "mathematics": ["math", "equation", "formula", "calculate", "theorem"],
            "science": ["experiment", "hypothesis", "molecule", "energy", "physics", "chemistry"],
            "biology": ["cell", "organism", "DNA", "protein", "evolution"],
            "history": ["century", "war", "empire", "civilization", "ancient"],
            "literature": ["author", "novel", "poem", "character", "narrative"],
            "computer_science": ["algorithm", "program", "code", "data", "software"]
        }
        
        for subject, keywords in subjects.items():
            if any(keyword in content_lower for keyword in keywords):
                return subject
        
        return "general"
    
    def save_training_data(self, examples: List[Dict], filename: str = "training_data.json"):
        """Save training examples to JSON file"""
        output_path = self.output_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(examples, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(examples)} training examples to {output_path}")
    
    def create_comprehensive_dataset(self, sources: Dict[str, str]) -> None:
        """Create a comprehensive training dataset from multiple sources"""
        all_examples = []
        
        # Process text files
        if "text_dir" in sources:
            print("Processing text files...")
            text_examples = self.process_text_files(sources["text_dir"])
            all_examples.extend(text_examples)
        
        # Process PDF files
        if "pdf_dir" in sources:
            print("Processing PDF files...")
            pdf_examples = self.process_pdf_files(sources["pdf_dir"])
            all_examples.extend(pdf_examples)
        
        # Create explanation examples
        print("Creating explanation examples...")
        explanation_examples = self.create_explanation_examples(all_examples)
        
        # Create Q&A examples
        print("Creating Q&A examples...")
        qa_examples = []
        for example in all_examples[:50]:  # Limit for demo
            content = example["content"]
            subject = example.get("subject", "general")
            qa_pairs = self.create_qa_pairs(content, subject)
            
            if qa_pairs:
                qa_example = {
                    "content": content,
                    "task": "questions",
                    "questions": qa_pairs,
                    "subject": subject,
                    "source": example.get("source", "unknown")
                }
                qa_examples.append(qa_example)
        
        # Combine all examples
        final_dataset = explanation_examples + qa_examples
        
        # Save dataset
        self.save_training_data(final_dataset, "comprehensive_training_data.json")
        
        # Save statistics
        self._save_dataset_stats(final_dataset)
    
    def _save_dataset_stats(self, dataset: List[Dict]):
        """Save dataset statistics"""
        stats = {
            "total_examples": len(dataset),
            "explanation_examples": len([ex for ex in dataset if ex.get("task") == "explanation"]),
            "question_examples": len([ex for ex in dataset if ex.get("task") == "questions"]),
            "subjects": {}
        }
        
        # Count by subject
        for example in dataset:
            subject = example.get("subject", "general")
            stats["subjects"][subject] = stats["subjects"].get(subject, 0) + 1
        
        # Save stats
        with open(self.output_dir / "dataset_stats.json", 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"Dataset statistics saved. Total examples: {stats['total_examples']}")

def main():
    parser = argparse.ArgumentParser(description="Prepare training data for Study Buddy")
    parser.add_argument("--text_dir", help="Directory containing text files")
    parser.add_argument("--pdf_dir", help="Directory containing PDF files")
    parser.add_argument("--output_dir", default="data/training", help="Output directory")
    
    args = parser.parse_args()
    
    # Initialize data preparator
    preparator = DataPreparator(args.output_dir)
    
    # Prepare sources
    sources = {}
    if args.text_dir:
        sources["text_dir"] = args.text_dir
    if args.pdf_dir:
        sources["pdf_dir"] = args.pdf_dir
    
    if not sources:
        print("No input directories specified. Creating sample data...")
        # Create some sample educational content
        sample_dir = Path("data/sample_content")
        sample_dir.mkdir(parents=True, exist_ok=True)
        
        sample_content = """
        Photosynthesis is a vital biological process that allows plants to convert light energy into chemical energy. 
        During photosynthesis, plants use sunlight, carbon dioxide from the atmosphere, and water from the soil to produce glucose and oxygen. 
        This process occurs primarily in the chloroplasts of plant cells, specifically in structures called thylakoids.
        
        The process of photosynthesis can be divided into two main stages: the light-dependent reactions and the light-independent reactions (Calvin cycle). 
        In the light-dependent reactions, chlorophyll absorbs sunlight and uses this energy to split water molecules, releasing oxygen as a byproduct. 
        The Calvin cycle uses the energy captured in the first stage to convert carbon dioxide into glucose.
        
        Photosynthesis is crucial for life on Earth because it produces the oxygen we breathe and forms the base of most food chains. 
        Without photosynthesis, there would be no oxygen in the atmosphere, and life as we know it could not exist.
        """
        
        with open(sample_dir / "photosynthesis.txt", 'w') as f:
            f.write(sample_content)
        
        sources["text_dir"] = str(sample_dir)
    
    # Create comprehensive dataset
    preparator.create_comprehensive_dataset(sources)
    
    print("Data preparation completed!")

if __name__ == "__main__":
    main() 
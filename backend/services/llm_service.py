import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
from typing import List, Dict, Optional
import json
import re
from pathlib import Path

class LLMService:
    def __init__(self, model_name: str = "microsoft/DialoGPT-medium"):
        """
        Initialize LLM service with a local model.
        For production, you'll want to use a larger model like GPT-J or LLaMA
        """
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_name = model_name
        self.model = None
        self.tokenizer = None
        self.generator = None
        
        # Check if custom trained model exists
        custom_model_path = Path("ml/models/study_buddy_model")
        if custom_model_path.exists():
            self.model_name = str(custom_model_path)
        
        self._load_model()
    
    def _load_model(self):
        """Load the model and tokenizer"""
        try:
            print(f"Loading model: {self.model_name}")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            
            # Add padding token if it doesn't exist
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None
            )
            
            # Create text generation pipeline
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if self.device == "cuda" else -1,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            )
            
            print(f"Model loaded successfully on {self.device}")
            
        except Exception as e:
            print(f"Error loading model: {e}")
            # Fallback to a smaller model
            self._load_fallback_model()
    
    def _load_fallback_model(self):
        """Load a smaller fallback model if the main model fails"""
        try:
            fallback_model = "distilgpt2"
            print(f"Loading fallback model: {fallback_model}")
            
            self.tokenizer = AutoTokenizer.from_pretrained(fallback_model)
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
                
            self.model = AutoModelForCausalLM.from_pretrained(fallback_model)
            
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=-1  # CPU only for fallback
            )
            
            print("Fallback model loaded successfully")
            
        except Exception as e:
            raise Exception(f"Failed to load any model: {e}")
    
    async def explain_text(self, text: str, focus_area: Optional[str] = None) -> str:
        """Generate explanation for the given text"""
        try:
            # Truncate text if too long
            max_input_length = 1000
            if len(text) > max_input_length:
                text = text[:max_input_length] + "..."
            
            # Create prompt for explanation
            if focus_area:
                prompt = f"""Explain the following educational content, focusing on {focus_area}:

Content: {text}

Explanation:"""
            else:
                prompt = f"""Explain the following educational content in simple terms:

Content: {text}

Explanation:"""
            
            # Generate explanation
            response = self.generator(
                prompt,
                max_length=len(prompt.split()) + 200,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            # Extract explanation from response
            generated_text = response[0]['generated_text']
            explanation = generated_text[len(prompt):].strip()
            
            # Clean up the explanation
            explanation = self._clean_generated_text(explanation)
            
            return explanation if explanation else "I couldn't generate a good explanation for this content. Please try with a shorter text or different focus area."
            
        except Exception as e:
            return f"Error generating explanation: {str(e)}"
    
    async def generate_questions(
        self, 
        text: str, 
        num_questions: int = 5, 
        difficulty: str = "medium"
    ) -> List[Dict[str, str]]:
        """Generate study questions from the given text"""
        try:
            # Truncate text if too long
            max_input_length = 800
            if len(text) > max_input_length:
                text = text[:max_input_length] + "..."
            
            questions = []
            
            # Generate different types of questions
            question_types = ["multiple_choice", "short_answer", "true_false"]
            
            for i in range(num_questions):
                question_type = question_types[i % len(question_types)]
                
                if question_type == "multiple_choice":
                    question_data = await self._generate_mcq(text, difficulty)
                elif question_type == "short_answer":
                    question_data = await self._generate_short_answer(text, difficulty)
                else:  # true_false
                    question_data = await self._generate_true_false(text, difficulty)
                
                if question_data:
                    questions.append(question_data)
            
            return questions[:num_questions]
            
        except Exception as e:
            print(f"Error generating questions: {e}")
            return [{"question": "What are the main points covered in this text?", 
                    "answer": "Please review the text and identify the key concepts.", 
                    "type": "short_answer", "difficulty": difficulty}]
    
    async def _generate_mcq(self, text: str, difficulty: str) -> Dict[str, str]:
        """Generate a multiple choice question"""
        prompt = f"""Based on this educational content, create a {difficulty} difficulty multiple choice question:

Content: {text}

Question:"""
        
        try:
            response = self.generator(
                prompt,
                max_length=len(prompt.split()) + 100,
                num_return_sequences=1,
                temperature=0.8,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            generated = response[0]['generated_text'][len(prompt):].strip()
            
            # Simple question extraction (you can make this more sophisticated)
            lines = generated.split('\n')
            question = lines[0] if lines else "What is the main topic discussed?"
            
            return {
                "question": self._clean_generated_text(question),
                "answer": "Review the content to find the correct answer",
                "type": "multiple_choice",
                "difficulty": difficulty
            }
            
        except Exception as e:
            return {
                "question": "What are the key concepts in this material?",
                "answer": "Identify and explain the main ideas presented",
                "type": "multiple_choice",
                "difficulty": difficulty
            }
    
    async def _generate_short_answer(self, text: str, difficulty: str) -> Dict[str, str]:
        """Generate a short answer question"""
        prompt = f"""Create a {difficulty} short answer question about this content:

Content: {text}

Question:"""
        
        try:
            response = self.generator(
                prompt,
                max_length=len(prompt.split()) + 80,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
            
            generated = response[0]['generated_text'][len(prompt):].strip()
            question = generated.split('\n')[0] if generated else "Explain the main concepts discussed."
            
            return {
                "question": self._clean_generated_text(question),
                "answer": "Answer should summarize key points from the content",
                "type": "short_answer",
                "difficulty": difficulty
            }
            
        except Exception as e:
            return {
                "question": "Summarize the main points of this material.",
                "answer": "Provide a concise summary of the key concepts",
                "type": "short_answer",
                "difficulty": difficulty
            }
    
    async def _generate_true_false(self, text: str, difficulty: str) -> Dict[str, str]:
        """Generate a true/false question"""
        return {
            "question": "This material covers important educational concepts. True or False?",
            "answer": "True - The material contains educational content that can be studied",
            "type": "true_false",
            "difficulty": difficulty
        }
    
    def _clean_generated_text(self, text: str) -> str:
        """Clean up generated text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove incomplete sentences at the end
        sentences = text.split('.')
        if len(sentences) > 1 and len(sentences[-1].strip()) < 10:
            text = '.'.join(sentences[:-1]) + '.'
        
        return text
    
    def get_model_info(self) -> Dict[str, str]:
        """Get information about the loaded model"""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "model_type": type(self.model).__name__ if self.model else "None"
        } 
#!/usr/bin/env python3
"""
Study Buddy Model Training Script

This script fine-tunes a pre-trained language model on educational content
for note explanation and question generation tasks.
"""

import os
import json
import argparse
from pathlib import Path
from typing import Dict, List, Optional
import torch
from datasets import Dataset, load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
    GPT2LMHeadModel,
    GPT2Tokenizer
)
from peft import (
    get_peft_config,
    get_peft_model,
    LoraConfig,
    TaskType,
    PeftModel
)
import wandb

class StudyBuddyTrainer:
    def __init__(
        self,
        model_name: str = "microsoft/DialoGPT-medium",
        output_dir: str = "models/study_buddy_model",
        use_lora: bool = True,
        max_length: int = 512
    ):
        self.model_name = model_name
        self.output_dir = Path(output_dir)
        self.use_lora = use_lora
        self.max_length = max_length
        
        # Create output directory
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize model and tokenizer
        self.tokenizer = None
        self.model = None
        self.peft_model = None
        
        self._setup_model()
    
    def _setup_model(self):
        """Initialize the model and tokenizer"""
        print(f"Loading model: {self.model_name}")
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        
        # Add special tokens if they don't exist
        special_tokens = {
            "pad_token": "[PAD]",
            "eos_token": "[EOS]",
            "bos_token": "[BOS]",
        }
        
        # Add special tokens for our tasks
        additional_tokens = [
            "[EXPLAIN]", "[QUESTION]", "[ANSWER]", 
            "[EASY]", "[MEDIUM]", "[HARD]",
            "[MCQ]", "[SHORT]", "[TRUE_FALSE]"
        ]
        
        # Set special tokens
        for token_type, token in special_tokens.items():
            if getattr(self.tokenizer, token_type) is None:
                setattr(self.tokenizer, token_type, token)
        
        # Add additional tokens
        self.tokenizer.add_tokens(additional_tokens)
        
        # Load model
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            device_map="auto" if torch.cuda.is_available() else None
        )
        
        # Resize token embeddings to accommodate new tokens
        self.model.resize_token_embeddings(len(self.tokenizer))
        
        # Setup LoRA if enabled
        if self.use_lora:
            self._setup_lora()
    
    def _setup_lora(self):
        """Setup LoRA (Low-Rank Adaptation) for efficient fine-tuning"""
        print("Setting up LoRA configuration...")
        
        peft_config = LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            inference_mode=False,
            r=16,  # Rank
            lora_alpha=32,  # Alpha parameter
            lora_dropout=0.1,  # Dropout
            target_modules=["c_attn", "c_proj", "c_fc"]  # Target modules for LoRA
        )
        
        self.peft_model = get_peft_model(self.model, peft_config)
        self.peft_model.print_trainable_parameters()
    
    def create_training_dataset(self, data_dir: str = "data/training") -> Dataset:
        """Create training dataset from educational content"""
        data_path = Path(data_dir)
        
        if not data_path.exists():
            print("Creating sample training data...")
            self._create_sample_data(data_path)
        
        # Load training examples
        training_examples = []
        
        # Load JSON files
        for json_file in data_path.glob("*.json"):
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                training_examples.extend(data)
        
        # Load text files
        for txt_file in data_path.glob("*.txt"):
            with open(txt_file, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                # Create basic training examples from text content
                training_examples.append({
                    "content": content,
                    "task": "explanation"
                })
        
        print(f"Loaded {len(training_examples)} training examples")
        
        # Convert to dataset format
        formatted_examples = []
        for example in training_examples:
            formatted_text = self._format_training_example(example)
            formatted_examples.append({"text": formatted_text})
        
        return Dataset.from_list(formatted_examples)
    
    def _create_sample_data(self, data_dir: Path):
        """Create sample training data for demonstration"""
        data_dir.mkdir(parents=True, exist_ok=True)
        
        sample_data = [
            {
                "content": "Photosynthesis is the process by which plants convert sunlight, carbon dioxide, and water into glucose and oxygen. This process occurs in the chloroplasts of plant cells.",
                "task": "explanation",
                "explanation": "Photosynthesis is like a plant's way of making food using sunlight. Just like how we eat food for energy, plants make their own food through photosynthesis. They take in sunlight through their leaves, breathe in carbon dioxide from the air, and absorb water through their roots. Then, they combine all these ingredients to make sugar (glucose) for energy and release oxygen as a bonus for us to breathe!"
            },
            {
                "content": "The water cycle describes how water moves through Earth's systems. It includes evaporation, condensation, precipitation, and collection.",
                "task": "questions",
                "questions": [
                    {
                        "question": "What are the four main stages of the water cycle?",
                        "answer": "The four main stages are evaporation, condensation, precipitation, and collection.",
                        "type": "short_answer",
                        "difficulty": "medium"
                    },
                    {
                        "question": "During which stage does water vapor turn back into liquid?",
                        "answer": "Condensation - when water vapor cools and turns back into liquid water droplets.",
                        "type": "short_answer",
                        "difficulty": "easy"
                    }
                ]
            },
            {
                "content": "Newton's first law of motion states that an object at rest stays at rest and an object in motion stays in motion with the same speed and in the same direction unless acted upon by an unbalanced force.",
                "task": "explanation",
                "explanation": "Newton's first law is about inertia - the tendency of things to keep doing what they're already doing. Imagine you're sitting in a car that suddenly stops. Your body keeps moving forward because of inertia. Or think about pushing a heavy box - it won't move until you apply enough force to overcome its inertia. This law basically says that things don't change their motion unless something makes them change."
            }
        ]
        
        # Save sample data
        with open(data_dir / "sample_training_data.json", 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, indent=2, ensure_ascii=False)
        
        print(f"Created sample training data at {data_dir}")
    
    def _format_training_example(self, example: Dict) -> str:
        """Format training example for the model"""
        content = example.get("content", "")
        task = example.get("task", "explanation")
        
        if task == "explanation":
            explanation = example.get("explanation", "")
            return f"[EXPLAIN] Content: {content} Explanation: {explanation} [EOS]"
        
        elif task == "questions":
            questions = example.get("questions", [])
            formatted_questions = []
            
            for q in questions:
                question_text = q.get("question", "")
                answer = q.get("answer", "")
                q_type = q.get("type", "short_answer")
                difficulty = q.get("difficulty", "medium")
                
                formatted_q = f"[QUESTION] [{difficulty.upper()}] [{q_type.upper()}] {question_text} [ANSWER] {answer}"
                formatted_questions.append(formatted_q)
            
            questions_str = " ".join(formatted_questions)
            return f"Content: {content} {questions_str} [EOS]"
        
        return f"Content: {content} [EOS]"
    
    def tokenize_function(self, examples):
        """Tokenize examples for training"""
        return self.tokenizer(
            examples["text"],
            truncation=True,
            padding=True,
            max_length=self.max_length,
            return_tensors="pt"
        )
    
    def train(
        self,
        dataset: Dataset,
        num_epochs: int = 3,
        batch_size: int = 4,
        learning_rate: float = 5e-5,
        save_steps: int = 500,
        eval_steps: int = 500,
        warmup_steps: int = 100,
        use_wandb: bool = False
    ):
        """Train the model"""
        
        if use_wandb:
            wandb.init(project="study-buddy", name="llm-training")
        
        # Tokenize dataset
        print("Tokenizing dataset...")
        tokenized_dataset = dataset.map(
            self.tokenize_function,
            batched=True,
            remove_columns=dataset.column_names
        )
        
        # Split dataset
        train_size = int(0.9 * len(tokenized_dataset))
        eval_size = len(tokenized_dataset) - train_size
        
        train_dataset = tokenized_dataset.select(range(train_size))
        eval_dataset = tokenized_dataset.select(range(train_size, train_size + eval_size))
        
        print(f"Training on {len(train_dataset)} examples")
        print(f"Evaluating on {len(eval_dataset)} examples")
        
        # Data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False
        )
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=str(self.output_dir),
            overwrite_output_dir=True,
            num_train_epochs=num_epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            warmup_steps=warmup_steps,
            prediction_loss_only=True,
            learning_rate=learning_rate,
            logging_dir=str(self.output_dir / "logs"),
            logging_steps=50,
            save_steps=save_steps,
            eval_steps=eval_steps,
            evaluation_strategy="steps",
            save_strategy="steps",
            load_best_model_at_end=True,
            metric_for_best_model="eval_loss",
            greater_is_better=False,
            report_to="wandb" if use_wandb else None,
            dataloader_num_workers=2,
            remove_unused_columns=False,
        )
        
        # Initialize trainer
        model_to_train = self.peft_model if self.use_lora else self.model
        
        trainer = Trainer(
            model=model_to_train,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            data_collator=data_collator,
            tokenizer=self.tokenizer,
        )
        
        # Train model
        print("Starting training...")
        trainer.train()
        
        # Save model
        print("Saving model...")
        trainer.save_model()
        self.tokenizer.save_pretrained(self.output_dir)
        
        if self.use_lora:
            # Save LoRA weights
            self.peft_model.save_pretrained(self.output_dir)
        
        print(f"Model saved to {self.output_dir}")
        
        if use_wandb:
            wandb.finish()

def main():
    parser = argparse.ArgumentParser(description="Train Study Buddy model")
    parser.add_argument("--model_name", default="microsoft/DialoGPT-medium", help="Pre-trained model name")
    parser.add_argument("--output_dir", default="models/study_buddy_model", help="Output directory")
    parser.add_argument("--data_dir", default="data/training", help="Training data directory")
    parser.add_argument("--epochs", type=int, default=3, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=4, help="Batch size")
    parser.add_argument("--learning_rate", type=float, default=5e-5, help="Learning rate")
    parser.add_argument("--use_lora", action="store_true", default=True, help="Use LoRA fine-tuning")
    parser.add_argument("--use_wandb", action="store_true", help="Use Weights & Biases logging")
    
    args = parser.parse_args()
    
    # Initialize trainer
    trainer = StudyBuddyTrainer(
        model_name=args.model_name,
        output_dir=args.output_dir,
        use_lora=args.use_lora
    )
    
    # Create dataset
    dataset = trainer.create_training_dataset(args.data_dir)
    
    # Train model
    trainer.train(
        dataset=dataset,
        num_epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        use_wandb=args.use_wandb
    )
    
    print("Training completed!")

if __name__ == "__main__":
    main() 
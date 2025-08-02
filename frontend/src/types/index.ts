export interface Note {
  id: string;
  filename: string;
  extracted_text: string;
  created_at: string;
  message?: string;
}

export interface Question {
  id: string;
  question_text: string;
  correct_answer: string;
  difficulty: string;
  question_type: string;
}

export interface ExplanationRequest {
  note_id: string;
  focus_area?: string;
  num_questions?: number;
  difficulty?: string;
}

export interface ExplanationResponse {
  note_id: string;
  explanation: string;
  focus_area?: string;
} 
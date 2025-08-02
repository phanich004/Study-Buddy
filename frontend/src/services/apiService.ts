import axios from 'axios';
import { Note, Question, ExplanationRequest, ExplanationResponse } from '../types';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const apiService = {
  // Upload a file
  uploadFile: async (file: File): Promise<Note> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },

  // Get all notes
  getNotes: async (): Promise<Note[]> => {
    const response = await api.get('/notes');
    return response.data;
  },

  // Get a specific note
  getNote: async (noteId: string): Promise<Note> => {
    const response = await api.get(`/notes/${noteId}`);
    return response.data;
  },

  // Delete a note
  deleteNote: async (noteId: string): Promise<void> => {
    await api.delete(`/notes/${noteId}`);
  },

  // Get explanation for a note
  getExplanation: async (request: ExplanationRequest): Promise<ExplanationResponse> => {
    const response = await api.post('/explain', request);
    return response.data;
  },

  // Generate questions for a note
  generateQuestions: async (request: ExplanationRequest): Promise<Question[]> => {
    const response = await api.post('/generate-questions', request);
    return response.data;
  },

  // Get questions for a note
  getNoteQuestions: async (noteId: string): Promise<Question[]> => {
    const response = await api.get(`/notes/${noteId}/questions`);
    return response.data;
  },
};

// Add response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      // Server responded with error status
      const message = error.response.data?.detail || error.response.data?.message || 'An error occurred';
      throw new Error(message);
    } else if (error.request) {
      // Network error
      throw new Error('Network error - please check your connection');
    } else {
      // Other error
      throw new Error(error.message || 'An unexpected error occurred');
    }
  }
); 
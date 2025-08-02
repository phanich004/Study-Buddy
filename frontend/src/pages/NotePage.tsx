import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Button,
  Card,
  CardContent,
  Grid,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  CircularProgress,
  Alert,
  Divider,
  IconButton,
} from '@mui/material';
import {
  ExpandMore,
  ArrowBack,
  Psychology,
  Quiz,
  Refresh,
} from '@mui/icons-material';
import { apiService } from '../services/apiService';
import { Note, Question, ExplanationRequest } from '../types';

const NotePage: React.FC = () => {
  const { noteId } = useParams<{ noteId: string }>();
  const navigate = useNavigate();
  
  const [note, setNote] = useState<Note | null>(null);
  const [questions, setQuestions] = useState<Question[]>([]);
  const [explanation, setExplanation] = useState<string>('');
  const [focusArea, setFocusArea] = useState<string>('');
  const [numQuestions, setNumQuestions] = useState<number>(5);
  const [difficulty, setDifficulty] = useState<string>('medium');
  
  const [loading, setLoading] = useState(false);
  const [loadingExplanation, setLoadingExplanation] = useState(false);
  const [loadingQuestions, setLoadingQuestions] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (noteId) {
      loadNote();
      loadQuestions();
    }
  }, [noteId]);

  const loadNote = async () => {
    if (!noteId) return;
    
    try {
      setLoading(true);
      const noteData = await apiService.getNote(noteId);
      setNote(noteData);
    } catch (err: any) {
      setError(err.message || 'Failed to load note');
    } finally {
      setLoading(false);
    }
  };

  const loadQuestions = async () => {
    if (!noteId) return;
    
    try {
      const questionsData = await apiService.getNoteQuestions(noteId);
      setQuestions(questionsData);
    } catch (err) {
      console.error('Error loading questions:', err);
    }
  };

  const handleGenerateExplanation = async () => {
    if (!noteId) return;
    
    try {
      setError(null);
      setLoadingExplanation(true);
      
      const request: ExplanationRequest = {
        note_id: noteId,
        focus_area: focusArea || undefined,
      };
      
      const response = await apiService.getExplanation(request);
      setExplanation(response.explanation);
    } catch (err: any) {
      setError(err.message || 'Failed to generate explanation');
    } finally {
      setLoadingExplanation(false);
    }
  };

  const handleGenerateQuestions = async () => {
    if (!noteId) return;
    
    try {
      setError(null);
      setLoadingQuestions(true);
      
      const request: ExplanationRequest = {
        note_id: noteId,
        num_questions: numQuestions,
        difficulty: difficulty,
      };
      
      const newQuestions = await apiService.generateQuestions(request);
      setQuestions(newQuestions);
    } catch (err: any) {
      setError(err.message || 'Failed to generate questions');
    } finally {
      setLoadingQuestions(false);
    }
  };

  const getDifficultyColor = (difficulty: string) => {
    switch (difficulty.toLowerCase()) {
      case 'easy': return 'success';
      case 'medium': return 'warning';
      case 'hard': return 'error';
      default: return 'default';
    }
  };

  const getQuestionTypeIcon = (type: string) => {
    switch (type) {
      case 'multiple_choice': return '🔤';
      case 'short_answer': return '✍️';
      case 'true_false': return '✅';
      default: return '❓';
    }
  };

  if (loading) {
    return (
      <Box className="loading-spinner">
        <CircularProgress size={60} />
        <Typography variant="h6" sx={{ mt: 2 }}>
          Loading note...
        </Typography>
      </Box>
    );
  }

  if (!note) {
    return (
      <Box textAlign="center" py={4}>
        <Typography variant="h5" color="error">
          Note not found
        </Typography>
        <Button 
          startIcon={<ArrowBack />} 
          onClick={() => navigate('/')}
          sx={{ mt: 2 }}
        >
          Back to Home
        </Button>
      </Box>
    );
  }

  return (
    <Box>
      <Box display="flex" alignItems="center" mb={3}>
        <IconButton onClick={() => navigate('/')} sx={{ mr: 2 }}>
          <ArrowBack />
        </IconButton>
        <Typography variant="h4" component="h1" flexGrow={1}>
          {note.filename}
        </Typography>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* Note Content */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Original Content
              </Typography>
              <Typography
                variant="body1"
                sx={{
                  whiteSpace: 'pre-wrap',
                  maxHeight: '500px',
                  overflow: 'auto',
                  backgroundColor: '#f9f9f9',
                  padding: 2,
                  borderRadius: 1,
                  fontFamily: 'monospace',
                  fontSize: '0.9rem',
                }}
              >
                {note.extracted_text}
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* AI Tools */}
        <Grid item xs={12} md={6}>
          {/* Explanation Section */}
          <Card sx={{ mb: 2 }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <Psychology sx={{ mr: 1, verticalAlign: 'middle' }} />
                AI Explanation
              </Typography>
              
              <TextField
                fullWidth
                label="Focus Area (optional)"
                placeholder="e.g., main concepts, formulas, key points"
                value={focusArea}
                onChange={(e) => setFocusArea(e.target.value)}
                sx={{ mb: 2 }}
                size="small"
              />
              
              <Button
                variant="contained"
                onClick={handleGenerateExplanation}
                disabled={loadingExplanation}
                startIcon={loadingExplanation ? <CircularProgress size={20} /> : <Psychology />}
                fullWidth
                sx={{ mb: 2 }}
              >
                {loadingExplanation ? 'Generating...' : 'Generate Explanation'}
              </Button>
              
              {explanation && (
                <Box
                  sx={{
                    backgroundColor: '#f0f7ff',
                    padding: 2,
                    borderRadius: 1,
                    border: '1px solid #e3f2fd',
                  }}
                >
                  <Typography variant="body1" className="explanation-text">
                    {explanation}
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>

          {/* Question Generation Section */}
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                <Quiz sx={{ mr: 1, verticalAlign: 'middle' }} />
                Study Questions
              </Typography>
              
              <Grid container spacing={2} sx={{ mb: 2 }}>
                <Grid item xs={6}>
                  <TextField
                    fullWidth
                    type="number"
                    label="Number of Questions"
                    value={numQuestions}
                    onChange={(e) => setNumQuestions(Number(e.target.value))}
                    inputProps={{ min: 1, max: 10 }}
                    size="small"
                  />
                </Grid>
                <Grid item xs={6}>
                  <FormControl fullWidth size="small">
                    <InputLabel>Difficulty</InputLabel>
                    <Select
                      value={difficulty}
                      onChange={(e) => setDifficulty(e.target.value)}
                      label="Difficulty"
                    >
                      <MenuItem value="easy">Easy</MenuItem>
                      <MenuItem value="medium">Medium</MenuItem>
                      <MenuItem value="hard">Hard</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
              </Grid>
              
              <Button
                variant="contained"
                onClick={handleGenerateQuestions}
                disabled={loadingQuestions}
                startIcon={loadingQuestions ? <CircularProgress size={20} /> : <Quiz />}
                fullWidth
                color="secondary"
              >
                {loadingQuestions ? 'Generating...' : 'Generate Questions'}
              </Button>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Questions Display */}
      {questions.length > 0 && (
        <Box sx={{ mt: 4 }}>
          <Typography variant="h5" component="h2" gutterBottom>
            Study Questions ({questions.length})
          </Typography>
          
          {questions.map((question, index) => (
            <Accordion key={question.id} className="question-card">
              <AccordionSummary expandIcon={<ExpandMore />}>
                <Box display="flex" alignItems="center" width="100%">
                  <Typography sx={{ mr: 1 }}>
                    {getQuestionTypeIcon(question.question_type)}
                  </Typography>
                  <Typography variant="body1" sx={{ flexGrow: 1, mr: 2 }}>
                    <strong>Q{index + 1}:</strong> {question.question_text}
                  </Typography>
                  <Chip
                    label={question.difficulty}
                    color={getDifficultyColor(question.difficulty) as any}
                    size="small"
                  />
                </Box>
              </AccordionSummary>
              <AccordionDetails>
                <Divider sx={{ mb: 2 }} />
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  <strong>Answer:</strong>
                </Typography>
                <Typography variant="body1">
                  {question.correct_answer}
                </Typography>
                <Box sx={{ mt: 2 }}>
                  <Chip
                    label={question.question_type.replace('_', ' ')}
                    variant="outlined"
                    size="small"
                  />
                </Box>
              </AccordionDetails>
            </Accordion>
          ))}
        </Box>
      )}
    </Box>
  );
};

export default NotePage; 
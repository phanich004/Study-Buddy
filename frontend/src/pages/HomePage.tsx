import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
  Alert,
  CircularProgress,
  IconButton,
} from '@mui/material';
import {
  CloudUpload,
  Description,
  Delete,
  Visibility,
  Quiz,
} from '@mui/icons-material';
import FileUpload from '../components/FileUpload';
import { apiService } from '../services/apiService';
import { Note } from '../types';

const HomePage: React.FC = () => {
  const [notes, setNotes] = useState<Note[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [uploadSuccess, setUploadSuccess] = useState<string | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    loadNotes();
  }, []);

  const loadNotes = async () => {
    try {
      setLoading(true);
      const notesData = await apiService.getNotes();
      setNotes(notesData);
    } catch (err) {
      setError('Failed to load notes');
      console.error('Error loading notes:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (file: File) => {
    try {
      setError(null);
      setUploadSuccess(null);
      const response = await apiService.uploadFile(file);
      setUploadSuccess(`File "${file.name}" uploaded successfully!`);
      await loadNotes(); // Refresh the notes list
    } catch (err: any) {
      setError(err.message || 'Failed to upload file');
      console.error('Upload error:', err);
    }
  };

  const handleDeleteNote = async (noteId: string, filename: string) => {
    if (window.confirm(`Are you sure you want to delete "${filename}"?`)) {
      try {
        await apiService.deleteNote(noteId);
        setNotes(notes.filter(note => note.id !== noteId));
      } catch (err) {
        setError('Failed to delete note');
        console.error('Delete error:', err);
      }
    }
  };

  const handleViewNote = (noteId: string) => {
    navigate(`/note/${noteId}`);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom align="center">
        Welcome to Study Buddy
      </Typography>
      <Typography variant="h6" color="text.secondary" align="center" paragraph>
        Upload your notes and let AI explain them and generate study questions
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {uploadSuccess && (
        <Alert severity="success" sx={{ mb: 2 }}>
          {uploadSuccess}
        </Alert>
      )}

      <Box sx={{ mb: 4 }}>
        <FileUpload onFileUpload={handleFileUpload} />
      </Box>

      <Typography variant="h5" component="h2" gutterBottom>
        Your Notes
      </Typography>

      {loading ? (
        <Box className="loading-spinner">
          <CircularProgress />
        </Box>
      ) : notes.length === 0 ? (
        <Card sx={{ textAlign: 'center', py: 4 }}>
          <CardContent>
            <Description sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
            <Typography variant="h6" color="text.secondary">
              No notes uploaded yet
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Upload your first note to get started with AI-powered explanations and questions
            </Typography>
          </CardContent>
        </Card>
      ) : (
        <Grid container spacing={3}>
          {notes.map((note) => (
            <Grid item xs={12} sm={6} md={4} key={note.id}>
              <Card className="note-card">
                <CardContent>
                  <Typography variant="h6" component="h3" noWrap>
                    {note.filename}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                    {formatDate(note.created_at)}
                  </Typography>
                  <Typography
                    variant="body2"
                    sx={{
                      display: '-webkit-box',
                      WebkitLineClamp: 3,
                      WebkitBoxOrient: 'vertical',
                      overflow: 'hidden',
                      textOverflow: 'ellipsis',
                      lineHeight: 1.4,
                      height: '4.2em',
                    }}
                  >
                    {note.extracted_text}
                  </Typography>
                </CardContent>
                <CardActions>
                  <Button
                    size="small"
                    startIcon={<Visibility />}
                    onClick={() => handleViewNote(note.id)}
                  >
                    View
                  </Button>
                  <Button
                    size="small"
                    startIcon={<Quiz />}
                    onClick={() => handleViewNote(note.id)}
                    color="secondary"
                  >
                    Study
                  </Button>
                  <IconButton
                    size="small"
                    onClick={() => handleDeleteNote(note.id, note.filename)}
                    color="error"
                    sx={{ ml: 'auto' }}
                  >
                    <Delete />
                  </IconButton>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}
    </Box>
  );
};

export default HomePage; 
import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { Container, AppBar, Toolbar, Typography, Box } from '@mui/material';
import { School } from '@mui/icons-material';
import HomePage from './pages/HomePage';
import NotePage from './pages/NotePage';
import './App.css';

function App() {
  return (
    <div className="App">
      <AppBar position="static" elevation={0}>
        <Toolbar>
          <School sx={{ mr: 2 }} />
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Study Buddy
          </Typography>
        </Toolbar>
      </AppBar>
      
      <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/note/:noteId" element={<NotePage />} />
        </Routes>
      </Container>
      
      <Box component="footer" sx={{ mt: 8, py: 3, textAlign: 'center', bgcolor: 'background.paper' }}>
        <Typography variant="body2" color="text.secondary">
          Study Buddy - AI-powered note assistant. Built with your own trained LLM.
        </Typography>
      </Box>
    </div>
  );
}

export default App; 
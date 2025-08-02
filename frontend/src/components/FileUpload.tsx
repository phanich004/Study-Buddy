import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import {
  Box,
  Typography,
  Button,
  LinearProgress,
  Alert,
} from '@mui/material';
import { CloudUpload } from '@mui/icons-material';

interface FileUploadProps {
  onFileUpload: (file: File) => Promise<void>;
}

const FileUpload: React.FC<FileUploadProps> = ({ onFileUpload }) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;

    // Validate file size (10MB limit)
    const maxSize = 10 * 1024 * 1024; // 10MB
    if (file.size > maxSize) {
      setError('File size must be less than 10MB');
      return;
    }

    try {
      setError(null);
      setUploading(true);
      await onFileUpload(file);
    } catch (err: any) {
      setError(err.message || 'Upload failed');
    } finally {
      setUploading(false);
    }
  }, [onFileUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'application/msword': ['.doc'],
      'image/png': ['.png'],
      'image/jpeg': ['.jpg', '.jpeg'],
      'text/plain': ['.txt'],
      'text/markdown': ['.md'],
    },
    multiple: false,
    disabled: uploading,
  });

  return (
    <Box>
      <Box
        {...getRootProps()}
        className={`upload-area ${isDragActive ? 'drag-active' : ''}`}
        sx={{
          opacity: uploading ? 0.6 : 1,
          cursor: uploading ? 'not-allowed' : 'pointer',
        }}
      >
        <input {...getInputProps()} />
        <CloudUpload sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
        
        {uploading ? (
          <>
            <Typography variant="h6" gutterBottom>
              Uploading and processing...
            </Typography>
            <LinearProgress sx={{ width: '60%', mx: 'auto', mb: 2 }} />
            <Typography variant="body2" color="text.secondary">
              Please wait while we extract text from your file
            </Typography>
          </>
        ) : isDragActive ? (
          <Typography variant="h6" color="primary">
            Drop your file here!
          </Typography>
        ) : (
          <>
            <Typography variant="h6" gutterBottom>
              Upload Your Notes
            </Typography>
            <Typography variant="body1" color="text.secondary" paragraph>
              Drag and drop your file here, or click to browse
            </Typography>
            <Button variant="contained" size="large" sx={{ mb: 2 }}>
              Choose File
            </Button>
            <Typography variant="body2" color="text.secondary">
              Supported formats: PDF, DOCX, DOC, PNG, JPG, TXT, MD
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Maximum file size: 10MB
            </Typography>
          </>
        )}
      </Box>

      {error && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {error}
        </Alert>
      )}
    </Box>
  );
};

export default FileUpload; 
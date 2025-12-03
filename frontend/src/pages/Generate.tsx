import React, { useState, useRef, useEffect } from 'react';
import { 
  Container, Box, Typography, Paper, Button, CircularProgress, 
  Stack, IconButton, Divider
} from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf';
import SendIcon from '@mui/icons-material/Send';
import RefreshIcon from '@mui/icons-material/Refresh';
import SmartToyIcon from '@mui/icons-material/SmartToy';
import PersonIcon from '@mui/icons-material/Person';
import InsertChartIcon from '@mui/icons-material/InsertChartOutlined';
import axios from 'axios';

interface Message {
  id: number;
  sender: 'bot' | 'user';
  text: string;
}

const Generate: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    { id: 1, sender: 'bot', text: 'Hello! I am your AI Data Analyst.\nUpload a CSV or Excel file to generate a strategic report.' }
  ]);
  
  // Changed to Array for multiple shortlisted charts
  const [chartUrls, setChartUrls] = useState<string[]>([]);
  const [analysisComplete, setAnalysisComplete] = useState(false);
  const messagesEndRef = useRef<null | HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      addMessage('user', `Attached file: ${e.target.files[0].name}`);
    }
  };

  const addMessage = (sender: 'bot' | 'user', text: string) => {
    setMessages(prev => [...prev, { id: Date.now(), sender, text }]);
  };

  const handleProcess = async () => {
    if (!file) return;
    setLoading(true);
    // Clear previous charts immediately on new process
    setChartUrls([]); 
    setAnalysisComplete(false);
    
    addMessage('bot', 'Ingesting data... Running statistical profiling & generating charts...');
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await axios.post('http://localhost:8000/analyze', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });

      // Backend now returns an array of chart URLs
      setChartUrls(res.data.charts || []);
      
      addMessage('bot', res.data.insight);
      addMessage('bot', '✅ Analysis Complete. Your Strategic PDF is ready.');
      setAnalysisComplete(true);
    } catch (error) {
      console.error(error);
      addMessage('bot', '❌ Error processing file. Please ensure it is a valid structured file (CSV/Excel).');
    } finally {
      setLoading(false);
    }
  };

  const downloadPDF = () => {
    window.open('http://localhost:8000/download/pdf', '_blank');
  };

  const reset = () => {
    setFile(null);
    setMessages([{ id: 1, sender: 'bot', text: 'Ready for the next dataset.' }]);
    setChartUrls([]);
    setAnalysisComplete(false);
  };

  return (
    <Container maxWidth="xl" sx={{ mt: 4, mb: 4, height: '85vh' }}>
      <Box sx={{ 
        display: 'flex', 
        flexDirection: { xs: 'column', md: 'row' }, 
        gap: 2, 
        height: '100%' 
      }}>
        
        {/* LEFT PANEL: Chat Interface */}
        <Box sx={{ flex: { xs: 'auto', md: 2 }, height: '100%', minWidth: 0 }}>
          <Paper elevation={3} sx={{ height: '100%', display: 'flex', flexDirection: 'column', overflow: 'hidden', borderRadius: 2 }}>
            
            <Box sx={{ p: 2, bgcolor: 'primary.main', color: 'white', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Typography variant="h6" sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <SmartToyIcon /> AI Analyst Agent
              </Typography>
              <IconButton color="inherit" onClick={reset} size="small" title="Reset Session">
                <RefreshIcon />
              </IconButton>
            </Box>

            <Box sx={{ flexGrow: 1, p: 3, overflowY: 'auto', bgcolor: '#f5f5f5' }}>
              {messages.map((msg) => (
                <Box key={msg.id} sx={{ display: 'flex', justifyContent: msg.sender === 'user' ? 'flex-end' : 'flex-start', mb: 2 }}>
                  <Paper 
                    elevation={1}
                    sx={{ 
                      p: 2, 
                      maxWidth: '80%', 
                      bgcolor: msg.sender === 'user' ? '#e3f2fd' : 'white',
                      borderRadius: msg.sender === 'user' ? '20px 20px 0 20px' : '20px 20px 20px 0'
                    }}
                  >
                    {msg.sender === 'bot' && <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.5 }}>AI Agent</Typography>}
                    <Typography variant="body1" sx={{ whiteSpace: 'pre-line' }}>{msg.text}</Typography>
                  </Paper>
                  {msg.sender === 'user' && <PersonIcon color="action" sx={{ ml: 1, mt: 1 }} />}
                </Box>
              ))}
              
              {loading && (
                 <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mt: 2 }}>
                   <CircularProgress size={20} />
                   <Typography variant="body2" color="text.secondary">Analyzing dataset...</Typography>
                 </Box>
              )}
              <div ref={messagesEndRef} />
            </Box>

            <Box sx={{ p: 2, bgcolor: 'white', borderTop: '1px solid #e0e0e0' }}>
               <Stack direction="row" spacing={2} alignItems="center">
                  <Button
                    component="label"
                    variant="outlined"
                    startIcon={<CloudUploadIcon />}
                    sx={{ flexGrow: 1, py: 1.5 }}
                  >
                    {file ? file.name : "Select CSV / Excel"}
                    <input type="file" hidden onChange={handleFileChange} accept=".csv,.xlsx,.json" />
                  </Button>
                  <Button 
                    variant="contained" 
                    endIcon={<SendIcon />} 
                    onClick={handleProcess}
                    disabled={!file || loading}
                    sx={{ px: 4, py: 1.5 }}
                  >
                    Analyze
                  </Button>
                </Stack>
            </Box>
          </Paper>
        </Box>

        {/* RIGHT PANEL: Visuals & Downloads */}
        <Box sx={{ flex: { xs: 'auto', md: 1 }, height: '100%', minWidth: 0 }}>
          <Stack spacing={2} sx={{ height: '100%' }}>
            
            {/* Charts List Card - Scrollable */}
            <Paper elevation={3} sx={{ p: 2, flexGrow: 1, borderRadius: 2, display: 'flex', flexDirection: 'column', bgcolor: 'white', overflow: 'hidden' }}>
              <Typography variant="h6" color="primary" gutterBottom sx={{textAlign: 'center'}}>
                 Shortlisted Visuals
              </Typography>
              <Divider sx={{ mb: 2 }} />
              
              <Box sx={{ flexGrow: 1, overflowY: 'auto', pr: 1 }}>
                {chartUrls.length > 0 ? (
                  <Stack spacing={2}>
                    {chartUrls.map((url, index) => (
                      <Paper key={index} elevation={2} sx={{ p: 1, borderRadius: 2 }}>
                        <img 
                          src={`${url}?t=${Date.now()}`} 
                          alt={`Chart ${index}`} 
                          style={{ width: '100%', borderRadius: '4px', display: 'block' }} 
                        />
                      </Paper>
                    ))}
                  </Stack>
                ) : (
                  <Box sx={{ textAlign: 'center', color: 'text.secondary', p: 4, mt: 4 }}>
                    <InsertChartIcon sx={{ fontSize: 60, opacity: 0.3 }} />
                    <Typography>Insights & Charts will appear here.</Typography>
                  </Box>
                )}
              </Box>
            </Paper>

            {/* Downloads Card */}
            <Paper elevation={3} sx={{ p: 3, borderRadius: 2, bgcolor: analysisComplete ? '#e8f5e9' : 'white' }}>
              <Typography variant="h6" gutterBottom>Export Report</Typography>
              <Button 
                variant="contained" 
                color="error" 
                startIcon={<PictureAsPdfIcon />} 
                onClick={downloadPDF}
                disabled={!analysisComplete}
                fullWidth
                size="large"
              >
                Download PDF Report
              </Button>
            </Paper>

          </Stack>
        </Box>

      </Box>
    </Container>
  );
};

export default Generate;
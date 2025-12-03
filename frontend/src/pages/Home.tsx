import React from 'react';
import { Box, Typography, Button, Container, Paper } from '@mui/material';
import { Link } from 'react-router-dom';
import RocketLaunchIcon from '@mui/icons-material/RocketLaunch';
import DescriptionIcon from '@mui/icons-material/Description';
import StorageIcon from '@mui/icons-material/Storage';
import AutoGraphIcon from '@mui/icons-material/AutoGraph';

const Home: React.FC = () => {
  return (
    <Box>
      {/* Hero Section */}
      <Box sx={{
        bgcolor: 'primary.main',
        color: 'white',
        py: 12, // Increased padding
        textAlign: 'center',
        background: 'linear-gradient(135deg, #0d47a1 0%, #00b0ff 100%)'
      }}>
        {/* Changed to 'lg' so text stays readable but centered */}
        <Container maxWidth="lg">
          <Typography variant="h2" gutterBottom fontWeight="bold" sx={{ fontSize: { xs: '2.5rem', md: '3.5rem' } }}>
            Data to Decisions in Seconds
          </Typography>
          <Typography variant="h5" sx={{ mb: 5, opacity: 0.9, fontWeight: 300 }}>
            The Universal Ingestion Engine that turns messy files into executive-ready PDF & PPT reports using Generative AI.
          </Typography>
          <Button 
            variant="contained" 
            color="secondary" 
            size="large" 
            component={Link} 
            to="/generate"
            startIcon={<RocketLaunchIcon />}
            sx={{ 
              px: 6, py: 2, 
              fontSize: '1.2rem', 
              borderRadius: '50px', // Modern rounded button
              bgcolor: 'white', 
              color: 'primary.main', 
              fontWeight: 'bold',
              '&:hover': { bgcolor: '#f5f5f5' } 
            }}
          >
            Generate Report Now
          </Button>
        </Container>
      </Box>

      {/* Features Section */}
      <Container maxWidth="xl" sx={{ py: 10 }}>
        <Box sx={{ 
          display: 'grid', 
          gridTemplateColumns: { xs: '1fr', md: 'repeat(3, 1fr)' }, 
          gap: 6, // More spacing
          maxWidth: '1200px', // Force center alignment for cards
          margin: '0 auto' // Center the grid itself
        }}>
          
          <Paper elevation={4} sx={{ p: 5, borderRadius: 4, textAlign: 'center', transition: '0.3s', '&:hover': { transform: 'translateY(-5px)' } }}>
            <StorageIcon color="primary" sx={{ fontSize: 60, mb: 3 }} />
            <Typography variant="h5" gutterBottom fontWeight="bold">Universal Ingestion</Typography>
            <Typography color="text.secondary">
              Drag & Drop CSV, Excel, or JSON. Our Python engine standardizes schema automatically.
            </Typography>
          </Paper>

          <Paper elevation={4} sx={{ p: 5, borderRadius: 4, textAlign: 'center', transition: '0.3s', '&:hover': { transform: 'translateY(-5px)' } }}>
            <AutoGraphIcon color="primary" sx={{ fontSize: 60, mb: 3 }} />
            <Typography variant="h5" gutterBottom fontWeight="bold">Automated Insights</Typography>
            <Typography color="text.secondary">
              Gemini AI detects anomalies, calculates trends, and writes strategy for you.
            </Typography>
          </Paper>

          <Paper elevation={4} sx={{ p: 5, borderRadius: 4, textAlign: 'center', transition: '0.3s', '&:hover': { transform: 'translateY(-5px)' } }}>
            <DescriptionIcon color="primary" sx={{ fontSize: 60, mb: 3 }} />
            <Typography variant="h5" gutterBottom fontWeight="bold">Instant Exports</Typography>
            <Typography color="text.secondary">
              Download Board-ready PDF reports and Editable PowerPoint slides instantly.
            </Typography>
          </Paper>

        </Box>
      </Container>
    </Box>
  );
};

export default Home;
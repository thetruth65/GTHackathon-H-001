import React from 'react';
import { AppBar, Toolbar, Typography, Button, Box, Container } from '@mui/material';
import { Link } from 'react-router-dom';
import AutoGraphIcon from '@mui/icons-material/AutoGraph';

const Navbar: React.FC = () => {
  return (
    <AppBar position="static" color="primary" elevation={0}>
      {/* Changed maxWidth to 'xl' for better alignment */}
      <Container maxWidth="xl">
        <Toolbar disableGutters>
          <AutoGraphIcon sx={{ mr: 1 }} />
          <Typography
            variant="h6"
            noWrap
            component={Link}
            to="/"
            sx={{
              mr: 2,
              display: 'flex',
              fontFamily: 'monospace',
              fontWeight: 700,
              letterSpacing: '.1rem',
              color: 'inherit',
              textDecoration: 'none',
              flexGrow: 1
            }}
          >
            InsightEngine
          </Typography>

          <Box>
            <Button color="inherit" component={Link} to="/">Home</Button>
            <Button 
              color="inherit" 
              component={Link} 
              to="/generate" 
              variant="outlined" 
              sx={{ ml: 2, borderColor: 'rgba(255,255,255,0.5)' }}
            >
              Launch App
            </Button>
          </Box>
        </Toolbar>
      </Container>
    </AppBar>
  );
};

export default Navbar;
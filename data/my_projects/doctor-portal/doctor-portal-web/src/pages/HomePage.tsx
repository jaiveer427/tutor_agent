import React from 'react';
import { Container, Typography, Box, Button, Grid, Paper } from '@mui/material';
import SuccessStories from '../components/SuccessStories';

const HomePage: React.FC = () => {


  return (
    <Container maxWidth="lg" sx={{ mt: 12}}>
        <Grid container spacing={8}>
        <Grid size={{xs:12,md:6}}> 
      <Box
        sx={{
          textAlign: 'center',
          py: 6,
          backgroundColor: '#ffffff',
          borderRadius: 2,
          boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
        }}
      >
        <Typography variant="h3" fontWeight="bold" gutterBottom style={{color:"#00AB55"}}>
          Your Health, Our Priority
        </Typography>
        <Typography variant="h6" color="text.secondary" sx={{ mb: 3 }}>
          Book appointments, consult with certified doctors, and manage your health online.
        </Typography>
        <Button variant="contained" size="large" href='/signup'>
          I want to get Healthy!
        </Button>
      </Box>
      </Grid>
      {/* Success Stories Vertical Carousel */}
        <Grid size={{xs:12,md:6}} >
          <SuccessStories/>
        </Grid>
      </Grid>

      {/* Services Section */}
      <Box sx={{ mt: 6 }}>
        <Typography variant="h4" fontWeight="bold" gutterBottom>
          Our Services
        </Typography>
        <Grid container spacing={4}>
          {[
            { title: 'Find Doctors', desc: 'Search and connect with top specialists.' },
            { title: 'Online Consultation', desc: 'Video consultations from the comfort of home.' },
            { title: 'Prescriptions', desc: 'Get e-prescriptions after consultations.' },
          ].map((service) => (
            <Grid  size={{xs:12,md:4}} key={service.title}>
              <Paper sx={{ p: 3, textAlign: 'center' }}>
                <Typography variant="h6" fontWeight="bold">
                  {service.title}
                </Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                  {service.desc}
                </Typography>
              </Paper>
            </Grid>
          ))}
        </Grid>
      </Box>
    </Container>
  );
};

export default HomePage;

import React from 'react';
import { Container, Typography, Grid, Paper, Avatar, Button } from '@mui/material';

const DoctorsPage: React.FC = () => {
    const doctors = [
        { name: 'Dr. Sarah Johnson', specialty: 'Cardiologist', image: '/doctor1.jpg' },
        { name: 'Dr. Rajesh Kumar', specialty: 'Dermatologist', image: '/doctor2.jpg' },
        { name: 'Dr. Emily Brown', specialty: 'Pediatrician', image: '/doctor3.jpg' },
    ];
    return (
        <Container maxWidth="lg" sx={{ mt: 4 }}>
            <Typography variant="h4" fontWeight="bold" gutterBottom>
                Available Doctors
            </Typography>
            <Grid container spacing={4}>
                {doctors.map((doc) => (
                    <Grid size={{ xs: 12, md: 4 }} key={doc.name}>
                        <Paper sx={{ p: 3, textAlign: 'center' }}>
                            <Avatar
                                alt={doc.name}
                                src={doc.image}
                                sx={{ width: 100, height: 100, margin: 'auto', mb: 2 }}
                            />
                            <Typography variant="h6" fontWeight="bold">
                                {doc.name}
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                                {doc.specialty}
                            </Typography>
                            <Button variant="contained" size="small" sx={{ mt: 2 }} href="/appointments">
                                Book Now
                            </Button>
                        </Paper>
                    </Grid>
                ))}
            </Grid>
        </Container>
    );
};

export default DoctorsPage;

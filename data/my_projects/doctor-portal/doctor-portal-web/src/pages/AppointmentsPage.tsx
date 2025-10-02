import React from 'react';
import {
  Container,
  Typography,
  Paper,
  TextField,
  Button,
  MenuItem,
  Stack
} from '@mui/material';

const AppointmentsPage: React.FC = () => {
  const specialties = ['Cardiology', 'Dermatology', 'Pediatrics', 'Neurology'];

  return (
    <Container maxWidth="sm" sx={{ mt: 4 }}>
      <Paper sx={{ p: 4 }}>
        <Typography variant="h5" fontWeight="bold" gutterBottom>
          Book an Appointment
        </Typography>
        <Stack spacing={3}>
          <TextField label="Full Name" variant="outlined" fullWidth />
          <TextField label="Email" variant="outlined" fullWidth />
          <TextField label="Specialty" select fullWidth>
            {specialties.map((spec) => (
              <MenuItem key={spec} value={spec}>
                {spec}
              </MenuItem>
            ))}
          </TextField>
          <TextField
            label="Preferred Date & Time"
            type="datetime-local"
            fullWidth
          />
          <Button variant="contained" size="large">
            Confirm Appointment
          </Button>
        </Stack>
      </Paper>
    </Container>
  );
};

export default AppointmentsPage;

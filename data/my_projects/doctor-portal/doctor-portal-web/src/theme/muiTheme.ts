import { createTheme } from '@mui/material/styles';

/* const theme = createTheme({
  palette: {
    primary: { main: '#00A86B' }, // adjust
    secondary: { main: '#0D47A1' },
    background: { default: '#f8fafb' }
  },
  components: {
    MuiCard: { styleOverrides: { root: { borderRadius: 12 }}},
    MuiButton: { styleOverrides: { root: { borderRadius: 10 } } }
  }
});
export default theme; */
const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2', // Fittr-like blue
    },
    secondary: {
      main: '#f50057', // Accent pink/red
    },
    background: {
      default: '#f9f9f9', // Light background
      paper: '#ffffff',
    },
    text: {
      primary: '#333333',
      secondary: '#666666',
    },
  },
  typography: {
    fontFamily: "'Inter', 'Roboto', 'Helvetica', 'Arial', sans-serif",
    h6: {
      fontWeight: 700,
    },
    button: {
      textTransform: 'none',
      fontWeight: 600,
    },
  },
  shape: {
    borderRadius: 8, // Slightly rounded components
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 6,
        },
      },
    },
    MuiAppBar: {
      styleOverrides: {
        root: {
          boxShadow: '0 2px 8px rgba(0, 0, 0, 0.05)',
        },
      },
    },
  },
});

export default theme;


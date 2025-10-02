import { useState } from "react"
import {
    Container,
    Typography,
    Paper,
    TextField,
    Button,
    Stack
} from '@mui/material';

const style = {
    position: 'absolute',
    top: '50%',
    left: '50%',
    transform: 'translate(-50%, -50%)',
};
const LoginPage: React.FC = () => {
    const [userData, setUserData] = useState({
        username: "",
        password: ""
    });

    return (<Container maxWidth="sm" sx={{ ...style,mt: 4 }}>
        <Paper sx={{ p: 4 }}>
            
            <Typography variant="h5" fontWeight="bold" gutterBottom>
                Login
            </Typography>
            <Stack spacing={3}>
                <TextField label="User Name" variant="outlined" fullWidth />
                <TextField label="Password" variant="outlined" fullWidth />

                <Button variant="contained" size="large">
                    Login
                </Button>
            </Stack>
        </Paper>
    </Container>)
}
export default LoginPage;
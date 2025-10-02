import React, { useState } from 'react';
import {
    AppBar,
    Toolbar,
    IconButton,
    Typography,
    Button,
    Drawer,
    List,
    ListItemButton,
    ListItemText,
    Box, Modal,
    Container
} from '@mui/material';
import MenuIcon from '@mui/icons-material/Menu';
import LoginPage from '../pages/LoginPage';
import SignupPage from '../pages/SignupPage';
import { useLocation } from 'react-router-dom';
//import Modal from '@mui/material/Modal';

const style = {
    position: 'absolute',
    top: '50%',
    left: '50%',
    transform: 'translate(-50%, -50%)',
    width: 712,
    height: 600,
    background: "white",
    border: "1px solid rgb(223, 227, 232)",
    boxShadow: 24,
    p: 4,
    overflowY: "auto",
    borderRadius: "8px"
};

const navLinks = [
    { title: 'Home', path: '/' },
    { title: 'Doctors', path: '/doctors' },
    { title: 'Appointments', path: '/appointments' },
    { title: 'Payments', path: '/payments' }
];

const Header: React.FC = () => {
    const location = useLocation();
    const [mobileOpen, setMobileOpen] = useState(false);
    const [open, setOpen] = useState(false);
    const handleOpen = () => setOpen(true);
    const handleClose = () => setOpen(false);
    const [signupOpen, setSignupOpen] = useState(false);
    const handleSignUpOpen = () => setSignupOpen(true);
    const handleSignUpClose = () => setSignupOpen(false);
    console.log("Location", location);


    const handleDrawerToggle = () => {
        setMobileOpen(!mobileOpen);
    };

    const drawer = (
        <Box onClick={handleDrawerToggle} sx={{ textAlign: 'center' }}>
            <Typography variant="h6" style={{ color: "#00AB55" }}>
                WeGiveYouHeath
            </Typography>
            <List>
                {navLinks.map((item) => (
                    <ListItemButton key={item.title} component="a" href={item.path}>
                        <ListItemText primary={item.title} />
                    </ListItemButton>
                ))}
                <ListItemButton component="a" >
                    <ListItemText primary="Login" />
                </ListItemButton>
                <ListItemButton component="a" >
                    <ListItemText primary="Register" />
                </ListItemButton>
            </List>
        </Box>
    );

    return (
        <>
            <AppBar position="static" sx={{ backgroundColor: '#ffffff', color: '#333', top: 0 }}>
                <Toolbar>
                    {/* Mobile Menu Button */}
                    <IconButton
                        color="inherit"
                        aria-label="open drawer"
                        edge="start"
                        onClick={handleDrawerToggle}
                        sx={{ mr: 2, display: { sm: 'none' } }}
                    >
                        <MenuIcon />
                    </IconButton>

                    {/* Logo */}
                    <Typography
                        variant="h6"
                        component="div"
                        sx={{ flexGrow: 1, fontWeight: 'bold', color: "#00AB55" }}
                    >
                        WeGiveYouHeath
                    </Typography>

                    {/* Desktop Nav Links */}
                    <Box sx={{ display: { xs: 'none', sm: 'block' } }}>
                        {navLinks.map((item) => (
                            <Button key={item.title} href={item.path} sx={{ color: '#333', fontWeight: 500 }}>
                                {item.title}
                            </Button>
                        ))}
                        <Button variant="outlined" sx={{ ml: 2 }} onClick={handleOpen}>
                            Login
                        </Button>
                        {location.pathname !== "/signup" && <Button variant="contained" sx={{ ml: 1 }} onClick={handleSignUpOpen}>
                            Signup
                        </Button>}
                    </Box>
                </Toolbar>
            </AppBar>

            {/* Mobile Drawer */}
            <Drawer
                anchor="left"
                open={mobileOpen}
                onClose={handleDrawerToggle}
                sx={{
                    display: { sm: 'none' },
                    '& .MuiDrawer-paper': { boxSizing: 'border-box', width: 240 }
                }}
            >
                {drawer}
            </Drawer>
            <Modal
                open={open}
                onClose={handleClose}
                aria-labelledby="login"
                aria-describedby="login-page"
            >
                <LoginPage />
            </Modal>
            <Modal

                open={signupOpen}
                onClose={handleSignUpClose}
                aria-labelledby="Signup"
                aria-describedby="Signup-page"

            >
                <Box sx={style} maxWidth="md">
                    <SignupPage />
                </Box>

            </Modal>
        </>
    );
};

export default Header;

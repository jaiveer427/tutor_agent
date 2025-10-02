import React, { useEffect, useState } from "react";
import {
    Container, Typography, Grid, TextField, Button, MenuItem, Box,
    InputLabel, Select, FormControl, Chip, OutlinedInput, InputAdornment,
    Link
} from "@mui/material";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import { useForm, Controller } from "react-hook-form";

const SPECIALITIES = [
    "Cardiology", "Dermatology", "Orthopedics", "Neurology", "Pediatrics", "General Physician"
];

interface SignupFormValues {
    role: string;
    fullName: string;
    email: string;
    password: string;
    countryCode: string;
    mobile: string;
    dob: string;
    gender: string;
    address: string;
    location: string;
    pincode: string;
    specialties?: string[];
    experience?: number;
    registrationNumber?: string;
    degrees?: FileList;
    fee?: number;
    clinicName?: string;
    availability: string;
}

const ValidatedTextField = ({ field, label, type = "text" }: any) => {
    const isValid = field.value && String(field.value).trim() !== "";
    return (
        <TextField
            {...field}
            type={type}
            label={label}
            fullWidth
            variant="outlined"
            sx={{
                "& .MuiOutlinedInput-root": {
                    "& fieldset": { borderColor: isValid ? "green" : undefined },
                    "&:hover fieldset": { borderColor: isValid ? "green" : undefined }
                }
            }}
            InputProps={{
                endAdornment: isValid ? (
                    <InputAdornment position="end">
                        <CheckCircleIcon sx={{ color: "green" }} />
                    </InputAdornment>
                ) : null
            }}
        />
    );
};

const SignupPage: React.FC = () => {
    const { control, handleSubmit, watch, resetField, setValue } = useForm<SignupFormValues>({
        defaultValues: { role: "patient", specialties: [] }
    });

    const [location, setLocation] = useState("");
    const role = watch("role");

    const getCurrentLocation = () => {
        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(async (pos) => {
                const { latitude, longitude } = pos.coords;
                try {
                    const res = await fetch(
                        `https://nominatim.openstreetmap.org/reverse?lat=${latitude}&lon=${longitude}&format=json`
                    );
                    const data = await res.json();
                    setLocation(data.display_name || "");
                    setValue("location", data.display_name || "");
                } catch (err) {
                    console.error("Error fetching location:", err);
                }
            });
        } else {
            alert("Geolocation not supported in your browser.");
        }
    };

    useEffect(() => {
        if (role === "patient") {
            resetField("specialties", { defaultValue: [] });
        }
        getCurrentLocation();
    }, [role, resetField]);

    const onSubmit = (data: SignupFormValues) => {
        console.log("Signup Data:", data);
    };

    return (
        <Container fixed>
             <Box sx={{width:"712px" ,height: '100vh' ,margin:"24px",left:"15%",position:"relative"}}>
            <Typography variant="h5" fontWeight="bold" gutterBottom sx={{ mb: 4 }}>
                Let's start your Health journey!
            </Typography>
            <Typography component={"p"} gutterBottom sx={{ mb: 4, mt: 2, textDecoration: "none" }}>
                Already have an account?
                <Link sx={{ color: "#00AB55", ml: 2 }} href="/login" >Sign in</Link>
            </Typography>

            <form onSubmit={handleSubmit(onSubmit)}>
                <Grid container spacing={3}>
                    {/* Role Selection */}
                    <Grid size={{ xs: 12 }}>
                        <Controller
                            name="role"
                            control={control}
                            render={({ field }) => (
                                <FormControl fullWidth>
                                    <InputLabel>User Type</InputLabel>
                                    <Select {...field} label="User Type">
                                        <MenuItem value="patient">Patient</MenuItem>
                                        <MenuItem value="doctor">Doctor</MenuItem>
                                    </Select>
                                </FormControl>
                            )}
                        />
                    </Grid>

                    {/* Common Fields */}
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Controller
                            name="fullName"
                            control={control}
                            render={({ field }) => <ValidatedTextField field={field} label="Full Name" />}
                        />
                    </Grid>
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Controller
                            name="email"
                            control={control}
                            render={({ field }) => <ValidatedTextField field={field} label="Email" type="email" />}
                        />
                    </Grid>
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Controller
                            name="password"
                            control={control}
                            render={({ field }) => <ValidatedTextField field={field} label="Password" type="password" />}
                        />
                    </Grid>
                    {/* Mobile Number with Country Code */}
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Box sx={{ display: "flex", gap: 1 }}>
                            {/* Country Code Selector */}
                            <Controller
                                name="countryCode"
                                control={control}
                                defaultValue="+91"
                                render={({ field }) => (
                                    <TextField
                                        select
                                        {...field}
                                        sx={{ width: "160px" }}
                                        label="Code"
                                    >
                                        {[
                                            { code: "+1", name: "USA", flag: "🇺🇸" },
                                            { code: "+91", name: "India", flag: "🇮🇳" },
                                            { code: "+44", name: "UK", flag: "🇬🇧" },
                                            { code: "+61", name: "Australia", flag: "🇦🇺" },
                                        ].map((c) => (
                                            <MenuItem key={c.code} value={c.code}>
                                                {c.flag}  {c.code}
                                            </MenuItem>
                                        ))}
                                    </TextField>
                                )}
                            />

                            {/* Mobile Input */}
                            <Controller
                                name="mobile"
                                control={control}
                                render={({ field }) => (
                                    <ValidatedTextField field={field}
                                        label="Mobile Number"
                                        type="tel"
                                        fullWidth
                                    />
                                )}
                            />
                        </Box>
                    </Grid>

                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Controller
                            name="dob"
                            control={control}
                            render={({ field }) => <ValidatedTextField field={field} label="Date of Birth" type="date" />}
                        />
                    </Grid>
                    <Grid size={{ xs: 12, sm: 6 }}>
                        <Controller
                            name="gender"
                            control={control}
                            render={({ field }) => <ValidatedTextField field={field} label="Gender" />}
                        />
                    </Grid>
                    <Grid size={{ xs: 12 }}>
                        <Controller
                            name="address"
                            control={control}
                            render={({ field }) => <ValidatedTextField field={field} label="Address" />}
                        />
                    </Grid>
                    <Grid size={{ xs: 12, sm: 8 }}>
                        <Controller
                            name="location"
                            control={control}
                            defaultValue={location}
                            render={({ field }) => (
                                <TextField {...field} label="Current Location" fullWidth value={location} />
                            )}
                        />
                    </Grid>
                    <Grid size={{ xs: 12, sm: 4 }}>
                        <Controller
                            name="pincode"
                            control={control}
                            render={({ field }) => <ValidatedTextField field={field} label="Pincode" />}
                        />
                    </Grid>

                    {/* Doctor Fields */}
                    {role === "doctor" && (
                        <>
                            <Grid size={{ xs: 12 }}>
                                <Controller
                                    name="specialties"
                                    control={control}
                                    render={({ field }) => (
                                        <FormControl fullWidth>
                                            <InputLabel>Specialties</InputLabel>
                                            <Select
                                                {...field}
                                                multiple
                                                input={<OutlinedInput label="Specialties" />}
                                                renderValue={(selected) => (
                                                    <Box sx={{ display: "flex", flexWrap: "wrap", gap: 0.5 }}>
                                                        {(selected as string[]).map((value) => (
                                                            <Chip key={value} label={value} />
                                                        ))}
                                                    </Box>
                                                )}
                                            >
                                                {SPECIALITIES.map((spec) => (
                                                    <MenuItem key={spec} value={spec}>
                                                        {spec}
                                                    </MenuItem>
                                                ))}
                                            </Select>
                                        </FormControl>
                                    )}
                                />
                            </Grid>
                            <Grid size={{ xs: 12, sm: 6 }}>
                                <Controller
                                    name="experience"
                                    control={control}
                                    render={({ field }) => <ValidatedTextField field={field} label="Years of Experience" type="number" />}
                                />
                            </Grid>
                            <Grid size={{ xs: 12, sm: 6 }}>
                                <Controller
                                    name="registrationNumber"
                                    control={control}
                                    render={({ field }) => <ValidatedTextField field={field} label="Medical Registration Number" />}
                                />
                            </Grid>
                            <Grid size={{ xs: 12, sm: 6 }}>
                                <Controller
                                    name="fee"
                                    control={control}
                                    render={({ field }) => <ValidatedTextField field={field} label="Consultation Fee" type="number" />}
                                />
                            </Grid>
                            <Grid size={{ xs: 12, sm: 6 }}>
                                <Controller
                                    name="clinicName"
                                    control={control}
                                    render={({ field }) => <ValidatedTextField field={field} label="Clinic/Hospital Name" />}
                                />
                            </Grid>
                            <Grid size={{ xs: 12, sm: 6 }}>
                                <Controller
                                    name="availability"
                                    control={control}
                                    render={({ field }) => <ValidatedTextField field={field} label="Availability" />}
                                />
                            </Grid>
                        </>
                    )}

                    {/* Submit Button */}
                    <Grid size={{ xs: 12 }} sx={{ textAlign: "right" }} >
                        <Button variant="contained" color="primary" type="submit" size="large">
                            Register
                        </Button>
                    </Grid>
                </Grid>
            </form>
            </Box>
        </Container >
    );
};

export default SignupPage;

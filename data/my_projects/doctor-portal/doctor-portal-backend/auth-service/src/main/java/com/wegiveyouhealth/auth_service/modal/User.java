package com.wegiveyouhealth.auth_service.modal;

import jakarta.persistence.*;
import lombok.*;

import java.time.LocalDate;
import java.util.Set;

@Entity
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
@Table(name = "users")
public class User {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String name;
    private String email;
    private String password;
    private String address;
    private LocalDate dateOfBirth;
    private String mobileNo;
    private String currentLocation; // Could store lat,long or address
    private String pincode;

    @Enumerated(EnumType.STRING)
    private UserType userType;
    // Doctor-specific
    @ElementCollection
    private Set<String> specialities; // multiple specialities

    private String registrationCertificate; // path or URL
    private String degrees; // comma-separated or JSON

    // For security
    private String role; // ROLE_PATIENT / ROLE_DOCTOR
}

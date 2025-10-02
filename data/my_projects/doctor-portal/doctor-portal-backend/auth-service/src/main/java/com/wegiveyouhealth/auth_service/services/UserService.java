package com.wegiveyouhealth.auth_service.services;

import com.wegiveyouhealth.auth_service.repo.UserRepo;
import org.springframework.stereotype.Service;

@Service
public class UserService {

    private final UserRepo userRepo;

    public UserService(UserRepo userRepo) {
        this.userRepo = userRepo;
    }
}

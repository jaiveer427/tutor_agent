package com.wegiveyouhealth.auth_service.repo;

import com.wegiveyouhealth.auth_service.modal.User;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface UserRepo extends JpaRepository<User,Long> {
    User findBYEmail(String email);
    User findByMobileNo(String mobileNo);
}

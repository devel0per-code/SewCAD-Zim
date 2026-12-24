package com.sewcad;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ProfileRepository extends JpaRepository<MeasurementProfile, Integer> {
    List<MeasurementProfile> findByClientIdOrderByProfileIdDesc(Integer clientId);
}

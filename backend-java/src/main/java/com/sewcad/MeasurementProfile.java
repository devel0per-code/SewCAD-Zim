package com.sewcad;

import jakarta.persistence.*;

@Entity @Table(name = "measurement_profiles")
public class MeasurementProfile {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Integer profileId;
    public Integer clientId;
    @Column(insertable = false, updatable = false)
    public java.time.LocalDateTime createdAt;
    public Double bust, waist, hip, shoulder, neck, backLength, armLength, inseam;
}

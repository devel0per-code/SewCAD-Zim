package com.sewcad;

import jakarta.persistence.*;

@Entity @Table(name = "clients")
public class Client {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Integer clientId;
    public String fullName;
    public String phone;
    public String notes;
}

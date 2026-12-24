package com.sewcad;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(ApiController.class)
class ApiControllerTest {
    @Autowired MockMvc mvc;
    @MockitoBean ClientRepository clients;
    @MockitoBean ProfileRepository profiles;

    @Test
    void addsClient() throws Exception {
        when(clients.save(any())).thenAnswer(call -> call.getArgument(0));
        mvc.perform(post("/api/clients").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"full_name\":\"Test Client\"}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.full_name").value("Test Client"));
    }

    @Test
    void rejectsBlankName() throws Exception {
        mvc.perform(post("/api/clients").contentType(MediaType.APPLICATION_JSON)
                        .content("{\"full_name\":\" \"}"))
                .andExpect(status().isBadRequest());
        verify(clients, never()).save(any());
    }

    @Test
    void unknownClientIsNotFound() throws Exception {
        when(clients.findById(99)).thenReturn(Optional.empty());
        mvc.perform(get("/api/clients/99/measurements")).andExpect(status().isNotFound());
    }
}

package com.sewcad;

import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientResponseException;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api")
public class ApiController {
    private final ClientRepository clients;
    private final ProfileRepository profiles;
    private final RestClient engine;

    public ApiController(ClientRepository clients, ProfileRepository profiles,
                         @Value("${engine.url}") String engineUrl) {
        this.clients = clients;
        this.profiles = profiles;
        this.engine = RestClient.builder().baseUrl(engineUrl)
                .requestFactory(new org.springframework.http.client.SimpleClientHttpRequestFactory()).build();
    }

    private Client find(Integer id) {
        return clients.findById(id).orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND));
    }

    @GetMapping("/clients")
    public List<Client> list() { return clients.findAll(); }

    @PostMapping("/clients")
    public Client add(@RequestBody Client c) {
        if (c.fullName == null || c.fullName.isBlank())
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "full_name is required");
        c.clientId = null;
        return clients.save(c);
    }

    @PutMapping("/clients/{id}")
    public Client update(@PathVariable Integer id, @RequestBody Client changes) {
        Client c = find(id);
        if (changes.fullName == null || changes.fullName.isBlank())
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "full_name is required");
        c.fullName = changes.fullName;
        c.phone = changes.phone;
        return clients.save(c);
    }

    @DeleteMapping("/clients/{id}")
    public void delete(@PathVariable Integer id) { clients.delete(find(id)); }

    @GetMapping("/clients/{id}/measurements")
    public List<MeasurementProfile> history(@PathVariable Integer id) {
        find(id);
        return profiles.findByClientIdOrderByProfileIdDesc(id);
    }

    @PostMapping("/clients/{id}/measurements")
    public MeasurementProfile save(@PathVariable Integer id, @RequestBody MeasurementProfile p) {
        find(id);
        p.profileId = null;
        p.clientId = id;
        return profiles.save(p);
    }

    @PostMapping("/patterns/generate")
    public ResponseEntity<String> generate(@RequestParam(defaultValue = "Bodice") String style,
                                           @RequestBody Map<String, Object> measurements) {
        try {
            String body = engine.post().uri("/generate?style={s}", style)
                    .contentType(MediaType.APPLICATION_JSON).body(measurements).retrieve().body(String.class);
            return ResponseEntity.ok().contentType(MediaType.APPLICATION_JSON).body(body);
        } catch (RestClientResponseException e) {
            return ResponseEntity.status(e.getStatusCode()).body(e.getResponseBodyAsString());
        }
    }
}

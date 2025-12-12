package com.example.aipresenter.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.*;
import java.util.stream.Collectors;

@RestController
@CrossOrigin(origins = "*") // Simple CORS for MVP
@RequestMapping("/api")
public class PresentationController {

    private static final String SLIDES_DIR = "slides";

    @PostMapping("/upload")
    public ResponseEntity<?> uploadSlides(@RequestParam("files") List<MultipartFile> files) {
        // Clear directory
        File dir = new File(SLIDES_DIR);
        if (dir.exists()) {
            for (File f : dir.listFiles()) f.delete();
        } else {
            dir.mkdir();
        }

        List<String> savedFiles = new ArrayList<>();
        try {
            for (MultipartFile file : files) {
                if (file.isEmpty()) continue;
                Path path = Path.of(SLIDES_DIR, file.getOriginalFilename());
                Files.copy(file.getInputStream(), path, StandardCopyOption.REPLACE_EXISTING);
                savedFiles.add(file.getOriginalFilename());
            }
        } catch (IOException e) {
            return ResponseEntity.internalServerError().body("Failed to upload: " + e.getMessage());
        }

        Map<String, Object> response = new HashMap<>();
        response.put("message", "Uploaded " + savedFiles.size() + " slides");
        response.put("slides", savedFiles);
        return ResponseEntity.ok(response);
    }

    @GetMapping("/current-state") // Keep old endpoint name or migrate to /state? Plan said /api/state but frontend uses /current-state. Wait, existing frontend calls ${apiUrl}/current-state. I should handle /api/current-state or change frontend. NO. 
    // Wait. Python was "/" root (or /current-state).
    // Java is mapped to "/api". So frontend needs update OR Java needs to map "/current-state". 
    // I will map "/current-state" at root? No, I'll update frontend later or just map it here carefully.
    // Let's stick to "/api" prefix for Java best practice, and I will update Frontend apiUrl or path.
    // Actually, to make it drop-in, I should maybe map "/current-state" directly? 
    // But I already put @RequestMapping("/api"). 
    // I I will change URL in Frontend to /api/current-state.
    
    // Actually, let's just make it compatible. I'll add a separate controller or method.
    // But security config secures /api/**. If I put /current-state outside /api, I need to secure it too.
    
    // Let's stick to /api/current-state and update frontend.
    // I also need to expose Static Files! standard Python did `app.mount("/slides")`.
    // Spring Boot needs ResourceHandler.
    
    public ResponseEntity<?> getState() {
        File dir = new File(SLIDES_DIR);
        String[] files = dir.list((d, name) -> name.endsWith(".png") || name.endsWith(".jpg"));
        List<String> slideList = files != null ? Arrays.asList(files) : new ArrayList<>();
        Collections.sort(slideList); // Ensure order

        Map<String, Object> state = new HashMap<>();
        state.put("slide_index", 0);
        state.put("total_slides", slideList.size());
        state.put("slides", slideList);
        state.put("current_slide", slideList.isEmpty() ? null : slideList.get(0));
        
        return ResponseEntity.ok(state);
    }
}

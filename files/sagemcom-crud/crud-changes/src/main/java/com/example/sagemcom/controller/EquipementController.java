package com.example.sagemcom.controller;

import com.example.sagemcom.dto.EquipementRequest;
import com.example.sagemcom.dto.EquipementResponse;
import com.example.sagemcom.service.EquipementService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.List;

@RestController
@RequestMapping("/api/equipements")
@CrossOrigin("*")
@RequiredArgsConstructor
@Tag(name = "Equipements", description = "CRUD + image upload for equipements")
public class EquipementController {

    private final EquipementService service;

    // ── GET all (with optional search + pagination) ──
    @Operation(summary = "List all equipements (paginated, searchable)")
    @GetMapping
    public ResponseEntity<Page<EquipementResponse>> getAll(
            @RequestParam(required = false) String search,
            Pageable pageable) {
        return ResponseEntity.ok(service.getAll(search, pageable));
    }

    // ── GET flat list (for dropdowns) ──
    @Operation(summary = "Get all equipements as flat list")
    @GetMapping("/all")
    public ResponseEntity<List<EquipementResponse>> getAllList() {
        return ResponseEntity.ok(service.getAll());
    }

    // ── GET by id ──
    @Operation(summary = "Get equipement by id")
    @GetMapping("/{id}")
    public ResponseEntity<EquipementResponse> getById(@PathVariable Long id) {
        return ResponseEntity.ok(service.getById(id));
    }

    // ── GET by category ──
    @Operation(summary = "Get equipements by category")
    @GetMapping("/category/{categoryId}")
    public ResponseEntity<List<EquipementResponse>> getByCategory(@PathVariable Long categoryId) {
        return ResponseEntity.ok(service.getByCategory(categoryId));
    }

    // ── CREATE (multipart: fields + image file) ──
    @Operation(summary = "Create equipement with image upload")
    @PostMapping(consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<EquipementResponse> create(
            @RequestParam @NotBlank String name,
            @RequestParam(required = false) String description,
            @RequestParam @NotNull Long categoryId,
            @RequestParam(required = false) MultipartFile file) throws IOException {
        EquipementRequest req = new EquipementRequest(name, description, categoryId);
        return ResponseEntity.status(HttpStatus.CREATED).body(service.create(req, file));
    }

    // ── UPDATE (multipart: fields + optional new image) ──
    @Operation(summary = "Update equipement (image optional)")
    @PutMapping(value = "/{id}", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<EquipementResponse> update(
            @PathVariable Long id,
            @RequestParam @NotBlank String name,
            @RequestParam(required = false) String description,
            @RequestParam @NotNull Long categoryId,
            @RequestParam(required = false) MultipartFile file) throws IOException {
        EquipementRequest req = new EquipementRequest(name, description, categoryId);
        return ResponseEntity.ok(service.update(id, req, file));
    }

    // ── DELETE ──
    @Operation(summary = "Delete equipement (also removes image file)")
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable Long id) {
        service.delete(id);
        return ResponseEntity.noContent().build();
    }
}

package com.example.sagemcom.service;

import com.example.sagemcom.dto.EquipementRequest;
import com.example.sagemcom.dto.EquipementResponse;
import com.example.sagemcom.entity.Category;
import com.example.sagemcom.entity.Equipement;
import com.example.sagemcom.repository.CategoryRepository;
import com.example.sagemcom.repository.EquipementRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

import java.io.IOException;
import java.nio.file.*;
import java.util.List;
import java.util.UUID;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Slf4j
public class EquipementService {

    private final EquipementRepository equipementRepo;
    private final CategoryRepository   categoryRepo;

    @Value("${file.upload-dir:./uploads}")
    private String uploadDir;

    @Value("${server.base-url:http://localhost:8084}")
    private String baseUrl;

    // ── READ ────────────────────────────────────────────────────────

    @Transactional(readOnly = true)
    public Page<EquipementResponse> getAll(String search, Pageable pageable) {
        Page<Equipement> page = (search != null && !search.isBlank())
            ? equipementRepo.search(search, pageable)
            : equipementRepo.findAll(pageable);
        return page.map(e -> EquipementResponse.from(e, baseUrl));
    }

    @Transactional(readOnly = true)
    public List<EquipementResponse> getAll() {
        return equipementRepo.findAll()
            .stream().map(e -> EquipementResponse.from(e, baseUrl))
            .collect(Collectors.toList());
    }

    @Transactional(readOnly = true)
    public EquipementResponse getById(Long id) {
        return EquipementResponse.from(findOrThrow(id), baseUrl);
    }

    @Transactional(readOnly = true)
    public List<EquipementResponse> getByCategory(Long categoryId) {
        return equipementRepo.findByCategoryId(categoryId)
            .stream().map(e -> EquipementResponse.from(e, baseUrl))
            .collect(Collectors.toList());
    }

    // ── CREATE ──────────────────────────────────────────────────────

    @Transactional
    public EquipementResponse create(EquipementRequest req, MultipartFile file) throws IOException {
        Category cat = categoryRepo.findById(req.categoryId())
            .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND,
                "Category not found: " + req.categoryId()));

        String filename = storeFile(file);

        Equipement e = Equipement.builder()
            .name(req.name())
            .description(req.description())
            .image(filename)
            .category(cat)
            .build();

        return EquipementResponse.from(equipementRepo.save(e), baseUrl);
    }

    // ── UPDATE ──────────────────────────────────────────────────────

    @Transactional
    public EquipementResponse update(Long id, EquipementRequest req, MultipartFile file) throws IOException {
        Equipement e = findOrThrow(id);

        Category cat = categoryRepo.findById(req.categoryId())
            .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND,
                "Category not found: " + req.categoryId()));

        e.setName(req.name());
        e.setDescription(req.description());
        e.setCategory(cat);

        if (file != null && !file.isEmpty()) {
            deleteFile(e.getImage());       // remove old file
            e.setImage(storeFile(file));    // store new file
        }

        return EquipementResponse.from(equipementRepo.save(e), baseUrl);
    }

    // ── DELETE ──────────────────────────────────────────────────────

    @Transactional
    public void delete(Long id) {
        Equipement e = findOrThrow(id);
        deleteFile(e.getImage());
        equipementRepo.delete(e);
    }

    // ── HELPERS ─────────────────────────────────────────────────────

    private Equipement findOrThrow(Long id) {
        return equipementRepo.findById(id)
            .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND,
                "Equipement not found: " + id));
    }

    /**
     * Saves a multipart file with a UUID-prefixed name to avoid collisions.
     * Returns the stored filename (not the full path).
     */
    private String storeFile(MultipartFile file) throws IOException {
        if (file == null || file.isEmpty()) return null;

        Path dir = Paths.get(uploadDir).toAbsolutePath().normalize();
        Files.createDirectories(dir);

        String ext      = getExtension(file.getOriginalFilename());
        String filename = UUID.randomUUID() + (ext.isEmpty() ? "" : "." + ext);
        Path   target   = dir.resolve(filename);

        Files.copy(file.getInputStream(), target, StandardCopyOption.REPLACE_EXISTING);
        log.info("Stored file: {}", target);
        return filename;
    }

    private void deleteFile(String filename) {
        if (filename == null || filename.isBlank()) return;
        try {
            Path file = Paths.get(uploadDir).toAbsolutePath().normalize().resolve(filename);
            Files.deleteIfExists(file);
        } catch (IOException ex) {
            log.warn("Could not delete file {}: {}", filename, ex.getMessage());
        }
    }

    private String getExtension(String original) {
        if (original == null) return "";
        int dot = original.lastIndexOf('.');
        return dot >= 0 ? original.substring(dot + 1).toLowerCase() : "";
    }
}

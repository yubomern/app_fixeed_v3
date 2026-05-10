package com.example.sagemcom.service;

import com.example.sagemcom.dto.CategoryRequest;
import com.example.sagemcom.dto.CategoryResponse;
import com.example.sagemcom.entity.Category;
import com.example.sagemcom.repository.CategoryRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class CategoryService {

    private final CategoryRepository repo;

    @Transactional(readOnly = true)
    public List<CategoryResponse> getAll() {
        return repo.findAll().stream().map(CategoryResponse::from).collect(Collectors.toList());
    }

    @Transactional(readOnly = true)
    public CategoryResponse getById(Long id) {
        return CategoryResponse.from(findOrThrow(id));
    }

    @Transactional
    public CategoryResponse create(CategoryRequest req) {
        if (repo.existsByNameIgnoreCase(req.name()))
            throw new ResponseStatusException(HttpStatus.CONFLICT,
                "Category already exists: " + req.name());
        Category c = Category.builder().name(req.name()).description(req.description()).build();
        return CategoryResponse.from(repo.save(c));
    }

    @Transactional
    public CategoryResponse update(Long id, CategoryRequest req) {
        Category c = findOrThrow(id);
        c.setName(req.name());
        c.setDescription(req.description());
        return CategoryResponse.from(repo.save(c));
    }

    @Transactional
    public void delete(Long id) {
        Category c = findOrThrow(id);
        if (!c.getEquipements().isEmpty())
            throw new ResponseStatusException(HttpStatus.CONFLICT,
                "Cannot delete category with " + c.getEquipements().size() + " equipement(s)");
        repo.delete(c);
    }

    private Category findOrThrow(Long id) {
        return repo.findById(id).orElseThrow(() ->
            new ResponseStatusException(HttpStatus.NOT_FOUND, "Category not found: " + id));
    }
}

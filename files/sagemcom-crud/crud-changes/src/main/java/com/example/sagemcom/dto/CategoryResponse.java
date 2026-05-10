package com.example.sagemcom.dto;

import com.example.sagemcom.entity.Category;

public record CategoryResponse(Long id, String name, String description, int equipementCount) {
    public static CategoryResponse from(Category c) {
        return new CategoryResponse(c.getId(), c.getName(), c.getDescription(),
            c.getEquipements().size());
    }
}

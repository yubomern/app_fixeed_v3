package com.example.sagemcom.dto;

import com.example.sagemcom.entity.Equipement;

import java.time.LocalDateTime;

public record EquipementResponse(
    Long id,
    String name,
    String description,
    String image,
    String imageUrl,
    Long categoryId,
    String categoryName,
    LocalDateTime createdAt,
    LocalDateTime updatedAt
) {
    public static EquipementResponse from(Equipement e, String baseUrl) {
        String imgUrl = (e.getImage() != null && !e.getImage().isBlank())
            ? baseUrl + "/uploads/" + e.getImage()
            : null;
        return new EquipementResponse(
            e.getId(), e.getName(), e.getDescription(),
            e.getImage(), imgUrl,
            e.getCategory().getId(), e.getCategory().getName(),
            e.getCreatedAt(), e.getUpdatedAt()
        );
    }
}

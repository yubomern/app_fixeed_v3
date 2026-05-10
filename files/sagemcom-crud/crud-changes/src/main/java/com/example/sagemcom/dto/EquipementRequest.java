package com.example.sagemcom.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

public record EquipementRequest(
    @NotBlank String name,
    String description,
    @NotNull Long categoryId
) {}

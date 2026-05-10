package com.example.sagemcom.repository;

import com.example.sagemcom.entity.Equipement;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;

public interface EquipementRepository extends JpaRepository<Equipement, Long> {

    List<Equipement> findByCategoryId(Long categoryId);

    Page<Equipement> findByCategoryId(Long categoryId, Pageable pageable);

    @Query("SELECT e FROM Equipement e JOIN FETCH e.category WHERE " +
           "(:search IS NULL OR LOWER(e.name) LIKE LOWER(CONCAT('%',:search,'%')) " +
           "OR LOWER(e.description) LIKE LOWER(CONCAT('%',:search,'%')))")
    Page<Equipement> search(@Param("search") String search, Pageable pageable);

    long countByCategoryId(Long categoryId);
}

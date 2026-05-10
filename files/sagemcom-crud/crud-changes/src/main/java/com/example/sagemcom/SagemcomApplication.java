package com.example.sagemcom;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.data.jpa.repository.config.EnableJpaAuditing;

@SpringBootApplication
@EnableJpaAuditing
public class SagemcomApplication {

	public static void main(String[] args) {
		SpringApplication.run(SagemcomApplication.class, args);
	}

}

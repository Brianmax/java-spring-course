package com.tienda.jwt;

import java.math.BigDecimal;

import com.tienda.jwt.entities.Product;
import com.tienda.jwt.repository.ProductRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class ProductConfiguration {
    @Bean
    CommandLineRunner seedProducts(ProductRepository products) {
        return args -> {
            if (products.count() == 0) {
                products.save(new Product(1, "Café", new BigDecimal("12.50")));
                products.save(new Product(2, "Té", new BigDecimal("8.75")));
                products.save(new Product(3, "Chocolate", new BigDecimal("15.00")));
            }
        };
    }
}

package com.tienda.jwt.controller;

import java.util.List;

import com.tienda.jwt.entities.Product;
import com.tienda.jwt.service.ProductService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/products")
public class ProductController {
    private final ProductService products;

    public ProductController(ProductService products) {
        this.products = products;
    }

    @GetMapping
    List<Product> all() {
        return products.all();
    }

    @GetMapping("/{id}")
    Product byId(@PathVariable int id) {
        return products.byId(id);
    }
}

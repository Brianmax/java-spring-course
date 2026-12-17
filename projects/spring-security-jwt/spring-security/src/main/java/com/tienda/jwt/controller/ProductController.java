package com.tienda.jwt.controller;

import java.util.List;

import com.tienda.jwt.entities.Product;
import com.tienda.jwt.service.ProductService;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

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
    public Product byId(@PathVariable int id) {
        return products.byId(id);
    }

    @PostMapping("/save")
    @ResponseStatus(HttpStatus.CREATED)
    public String create() {
        return "Producto creado";
    }

    @PutMapping("/{id}")
    public String update() {
        return "Producto actualizado";
    }
}

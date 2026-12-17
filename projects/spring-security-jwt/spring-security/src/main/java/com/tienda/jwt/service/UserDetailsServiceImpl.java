package com.tienda.jwt.service;

import com.tienda.jwt.entities.Role;
import com.tienda.jwt.entities.UserApp;
import com.tienda.jwt.repository.UserAppRepository;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
@Service
public class UserDetailsServiceImpl implements UserDetailsService {
    private final UserAppRepository userAppRepository;

    public UserDetailsServiceImpl(UserAppRepository userAppRepository) {
        this.userAppRepository = userAppRepository;
    }

    @Override
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        UserApp userApp = userAppRepository.findByUsername(username).orElse(null);
        if (userApp == null) {
            throw new UsernameNotFoundException("Usuario no encontrado");
        }
        // Extraemos el role del usuario
        Role role = userApp.getRole();

        // Convertimos el role al formato de spring security
        SimpleGrantedAuthority roleSpringSecurity = new SimpleGrantedAuthority("ROLE_" + role.getName());

        // creamos el array de roles
        ArrayList<SimpleGrantedAuthority> roles = new ArrayList<>();

        // agregamos el unico role de usuario a la lista
        roles.add(roleSpringSecurity);
        User user = new User(username, userApp.getPassword(), roles);
        return user;
    }
}

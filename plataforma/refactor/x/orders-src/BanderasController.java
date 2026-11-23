package works.weave.socks.orders.controllers;

import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestMethod;
import org.springframework.web.bind.annotation.RestController;
import works.weave.socks.orders.config.Banderas;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Control point of the treatment flags (thesis, flagged image).
 *
 *   GET  /admin/estado                     -> {"agregacion": false, "proyeccion": false}
 *   POST /admin/brazo {"agregacion": true} -> the state in force after the change
 *
 * An unknown flag or a value that is not a boolean is rejected with 400 and changes nothing.
 */
@RestController
public class BanderasController {

    @RequestMapping(path = "/admin/estado", method = RequestMethod.GET, produces = MediaType.APPLICATION_JSON_VALUE)
    public Map<String, Object> estado() {
        return Banderas.actual().comoMapa();
    }

    @RequestMapping(path = "/admin/brazo", method = RequestMethod.POST, consumes = MediaType.APPLICATION_JSON_VALUE,
            produces = MediaType.APPLICATION_JSON_VALUE)
    public ResponseEntity<Map<String, Object>> brazo(@RequestBody Map<String, Object> cambios) {
        try {
            return ResponseEntity.ok(Banderas.fijar(cambios).comoMapa());
        } catch (IllegalArgumentException e) {
            Map<String, Object> error = new LinkedHashMap<>();
            error.put("error", e.getMessage());
            error.put("estado", Banderas.actual().comoMapa());
            return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(error);
        }
    }
}

package works.weave.socks.orders.config;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Treatment flags of the flagged orders image (thesis, campaigns E1, S2 and S3).
 *
 * agregacion  off: the three upstream reads to user (customer, address, card).
 *             on:  one aggregated read, GET /customers/{id}/checkout (native R2).
 * proyeccion  on:  the three separate reads ask user only for the fields orders uses
 *             (?campos=...). It has no effect while agregacion is on.
 *
 * Both start off, so a fresh pod behaves as upstream 0.4.7. The state is read once
 * per order and changed at run time through /admin/brazo, without restarting the JVM.
 */
public final class Banderas {
    public static final String AGREGACION = "agregacion";
    public static final String PROYECCION = "proyeccion";

    private static volatile Estado estado = new Estado(false, false);

    private Banderas() {
    }

    public static Estado actual() {
        return estado;
    }

    /** Replaces the given flags; the others keep their value. All or nothing. */
    public static synchronized Estado fijar(Map<String, Object> cambios) {
        boolean agregacion = estado.agregacion;
        boolean proyeccion = estado.proyeccion;
        for (Map.Entry<String, Object> e : cambios.entrySet()) {
            if (!(e.getValue() instanceof Boolean)) {
                throw new IllegalArgumentException("flag " + e.getKey() + " must be true or false");
            }
            boolean valor = (Boolean) e.getValue();
            if (AGREGACION.equals(e.getKey())) {
                agregacion = valor;
            } else if (PROYECCION.equals(e.getKey())) {
                proyeccion = valor;
            } else {
                throw new IllegalArgumentException("unknown flag: " + e.getKey());
            }
        }
        estado = new Estado(agregacion, proyeccion);
        return estado;
    }

    /** Immutable snapshot, so one order sees one consistent combination. */
    public static final class Estado {
        public final boolean agregacion;
        public final boolean proyeccion;

        Estado(boolean agregacion, boolean proyeccion) {
            this.agregacion = agregacion;
            this.proyeccion = proyeccion;
        }

        public Map<String, Object> comoMapa() {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put(AGREGACION, agregacion);
            m.put(PROYECCION, proyeccion);
            return m;
        }
    }
}

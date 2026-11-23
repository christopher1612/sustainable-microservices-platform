# Receta de las imágenes del caso

2026-11-07. Todas las imágenes de la tesis se reconstruyen desde el repositorio con un solo comando:

```sh
plataforma/refactor/construir.sh --cargar orders-obs orders-r2-obs user-r2 orders-r4-obs user-r4 sondeo
```

`--cargar` importa cada imagen en los tres nodos del clúster kind `tesis`. Sin esa opción, solo construye.

## Fuente de `orders`

`microservices-demo/orders`, tag `0.4.7`, commit `e97ec65`. El script clona ese tag y se detiene si el commit no coincide. Cada archivo de superposición reemplaza al archivo de la fuente que tiene el mismo paquete Java y el mismo nombre de clase. El JAR se compila con `maven:3.8.8-eclipse-temurin-8` y corre sobre `eclipse-temurin:8-jre`.

| Imagen | Superposición sobre `orders` 0.4.7 | Dockerfile |
|---|---|---|
| `tesis-orders-obs:0.4.7` | `observacion/RestProxyTemplate.java`, `observacion/SizeTagInterceptor.java`, `observacion/AsyncGetService.java` | `observacion/Dockerfile` |
| `tesis-orders-r2-obs:0.4.7` | `r2/orders-src/*.java` (controlador R2, `Checkout`, `AsyncGetService.getJson` y el mismo interceptor) | `observacion/Dockerfile.r2` |
| `tesis-orders-r4-obs:0.4.7` | las tres de `observacion/` más `r4/orders-src/OrdersController.java` | `observacion/Dockerfile.r2` |

La superposición de observación solo añade las etiquetas `http.request.size` y `http.response.size` a la span cliente de Sleuth. La ruta, el cuerpo y el código de estado no cambian.

## Imágenes de `user` y del componente de R3

| Imagen | Base | Qué añade |
|---|---|---|
| `tesis-user-r2:0.4.7` | `weaveworksdemos/user:0.4.7` | `r2/checkout/main.go`, compilado con `golang:1.22` (`/customers/{id}/checkout`) |
| `tesis-user-r4:0.4.7` | `weaveworksdemos/user:0.4.7` | `r4/proyeccion/main.go`, compilado con `golang:1.22` (`?campos=` sobre `/customers/{id}`, `/addresses/{id}` y `/cards/{id}`) |
| `tesis-sondeo:1.0` | `python:3.12-slim` | `r3/sondeo.py`, sin dependencias |

## Verificación de la reconstrucción

El 2026-11-07 se reconstruyeron `tesis-orders-obs` y `tesis-orders-r2-obs` con esta receta y se compararon con las imágenes usadas el 2026-11-05, que se conservan como `:0.4.7-previa`:

- **Clases y recursos:** se comparó el SHA-256 de cada archivo de `BOOT-INF/classes`. Las 40 entradas de `orders-obs` y las 39 de `orders-r2-obs` son idénticas byte a byte.
- **Dependencias:** la lista de `BOOT-INF/lib` es idéntica en ambas imágenes.

## Desviaciones respecto de la receta anterior

1. **Superposición que faltaba.** La imagen original de observación se había construido con un `AsyncGetService` modificado (`halTemplate.setInterceptors(...)`) que no estaba versionado. Ahora está en `observacion/AsyncGetService.java`. En `orders` 0.4.7, `halTemplate` se construye pero no envía ninguna petición: `getResource`, `getDataList` y `postResource` usan `restProxyTemplate.getRestTemplate()`. Por eso las GET HAL hacia `user` ya pasaban por la plantilla instrumentada; la línea añadida es inerte.
2. **Binario de R2.** `tesis-user-r2` copiaba un binario `checkout-proxy` precompilado e ignorado por git. Ahora se compila desde `r2/checkout/main.go` en una etapa `golang:1.22`. La fuente es la misma; el binario no es idéntico byte a byte (el anterior se compiló con go1.27).
3. **Imágenes base.** Las bases se fijan por tag, no por digest. El JRE de las imágenes del 2026-11-05 es Temurin `1.8.0_504-b01`.

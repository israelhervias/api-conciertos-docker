# API REST de conciertos con Docker Compose

Práctica de gestión de conciertos con FastAPI, Nginx y PostgreSQL. La API permite crear, consultar, actualizar y borrar conciertos.

## Servicios

| Servicio | Función | Acceso |
| --- | --- | --- |
| `gateway` | Nginx reenvía las peticiones a `info_conciertos:8080`. | Puerto `80` del equipo. |
| `info_conciertos` | FastAPI valida las peticiones con Pydantic y accede a PostgreSQL con SQLAlchemy. | Puerto `8080` del equipo para acceso directo. |
| `db` | PostgreSQL 16 almacena los conciertos. | Puerto `5432` dentro de la red privada de Compose. |

## Configuración

En un clon nuevo, copia las plantillas [midb.env.example](microservicios/db/midb.env.example) y [ms.env.example](microservicios/infoconciertos/ms.env.example) desde la raíz del proyecto.

~~~powershell
Copy-Item microservicios/db/midb.env.example microservicios/db/midb.env
Copy-Item microservicios/infoconciertos/ms.env.example microservicios/infoconciertos/ms.env
~~~

Elige una contraseña para PostgreSQL y sustituye el valor de ejemplo tanto en `POSTGRES_PASSWORD` como en `DATABASE_URL`. El usuario y el nombre de la base de datos también deben coincidir. Dentro de Compose, PostgreSQL está en `db:5432`.

Si ya tienes los archivos locales, consérvalos. PostgreSQL aplica las variables de inicialización al crear un volumen vacío.


## Arrancar y detener la práctica

Con Docker y Docker Compose en ejecución, abre una terminal en la raíz del proyecto y ejecuta:

~~~powershell
docker compose up -d --build --wait
docker compose ps
~~~

Compose espera a que PostgreSQL supere su comprobación de salud antes de iniciar la API. FastAPI crea la tabla `conciertos` al arrancar si todavía no existe.

Para detener la práctica, ejecuta `docker compose down`. El volumen `db_data` conserva los datos entre arranques. Para reactivarla de nuevo `docker compose up`.
 
## Panel de conciertos con Streamlit

Tras arrancar Docker Compose, abre el [panel de conciertos](http://localhost/panel/).

- **Nuevo concierto** guarda el nombre, la descripción, la fecha y hora del concierto, la apertura de venta y las entradas en venta.
- **Analítica** muestra los conciertos registrados, las entradas en venta, la media de entradas por concierto y dos gráficos mensuales. El selector de mes filtra las métricas, los gráficos y la tabla.
- Al guardar un concierto, la analítica vuelve a consultar la API. Usa **Actualizar datos** para cargar cambios hechos desde Swagger u otro cliente.

Nginx publica el microservicio Streamlit en `/panel/`. Streamlit usa `GET /conciertos` y `POST /conciertos` contra FastAPI por la red de Compose. La API guarda los datos en PostgreSQL. Las métricas se calculan a partir de las entradas en venta registradas.

## Probar la API

Abre [Swagger UI](http://localhost/) para probar las rutas a través de Nginx. También puedes abrir [Swagger directamente en FastAPI](http://localhost:8080/).

| Método | Ruta | Operación |
| --- | --- | --- |
| `GET` | `/conciertos` | Lista los conciertos por fecha ascendente. |
| `POST` | `/conciertos` | Crea un concierto y devuelve sus datos con el ID generado. |
| `GET` | `/conciertos/{concierto_id}` | Consulta un concierto por ID. |
| `PUT` | `/conciertos/{concierto_id}` | Actualiza los datos del concierto, incluido el número de entradas en venta. |
| `DELETE` | `/conciertos/{concierto_id}` | Elimina un concierto por ID. |

En Swagger UI, abre `POST /conciertos`, pulsa **Try it out** y envía este JSON:

~~~json
{
  "nombre": "Concierto de invierno",
  "descripcion": "Música en directo en el auditorio municipal",
  "fecha": "2027-01-23T20:00:00",
  "fecha_apertura_venta": "2027-01-10T10:00:00",
  "entradas_en_venta": 150
}
~~~

Usa el `id` de la respuesta para consultar, actualizar o borrar el concierto. Para actualizarlo, envía los cinco campos del ejemplo con los valores que quieras guardar. Si el concierto no existe, la API devuelve un `404`.

## Archivos principales

- [docker-compose.yaml](docker-compose.yaml) define los servicios, las redes y el volumen de datos.
- [nginx.conf](microservicios/nginx/nginx.conf) configura el gateway.
- [app.py](microservicios/infoconciertos/app.py) contiene los modelos y las rutas de la API.
- [Dockerfile](microservicios/infoconciertos/Dockerfile) instala las dependencias y arranca Uvicorn en el puerto `8080`.

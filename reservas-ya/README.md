\# Reservas Ya — Plataforma de Hospedajes en La Paz



Plataforma web contenerizada para la búsqueda de alojamientos y gestión de reservas en la ciudad de La Paz, Bolivia. Todos los servicios se orquestan mediante un único archivo `compose.yaml` sobre una red privada (`172.28.0.0/24`), con \*\*Nginx\*\* como única puerta de entrada, resolución de nombres interna mediante \*\*CoreDNS\*\*, autenticación con \*\*Keycloak\*\*, API REST en \*\*FastAPI\*\*, base de datos \*\*PostgreSQL\*\* y monitoreo continuo con \*\*Uptime Kuma\*\*.



\---



\## Arquitectura y Servicios



| Servicio | Contenedor | Tecnología / Imagen | Rol en la plataforma |

| :--- | :--- | :--- | :--- |

| \*\*Gateway (Proxy Inverso)\*\* | `reservas\_nginx\_gateway` | `nginx:1.27-alpine` | Única puerta de entrada en el puerto `80`; enruta por subdominio hacia los servicios internos. |

| \*\*DNS Interno\*\* | `reservas\_dns` | `coredns/coredns:1.11.3` | Resuelve la zona local `reservasya.test` y reenvía consultas externas a `8.8.8.8`. |

| \*\*Cliente Web\*\* | `reservas\_web\_static` | `nginx:1.27-alpine` | Sirve la interfaz web del portal (`portal.reservasya.test`). |

| \*\*Backend (API REST)\*\* | `reservas\_backend` | `python:3.12-slim` + `FastAPI 0.115.0` | Lógica de negocio, consulta de alojamientos y gestión de reservas (`api.reservasya.test`). |

| \*\*Autenticación (Login)\*\* | `reservas\_login` | `quay.io/keycloak/keycloak:26.0` | Gestión de identidad y emisión de tokens OpenID Connect (`login.reservasya.test`). |

| \*\*Base de Datos\*\* | `reservas\_db` | `postgres:16-alpine` | Almacenamiento relacional de alojamientos y reservas con restricciones de integridad. |

| \*\*Monitoreo (Estado)\*\* | `reservas\_estado` | `louislam/uptime-kuma:1` | Supervisión de disponibilidad y página pública de estado (`estado.reservasya.test`). |



\### Nombres de dominio internos (`reservasya.test`)

\* \*\*Portal web:\*\* `http://portal.reservasya.test`

\* \*\*API Backend y documentación OpenAPI:\*\* `http://api.reservasya.test` (`http://api.reservasya.test/docs`)

\* \*\*Inicio de sesión (Keycloak):\*\* `http://login.reservasya.test`

\* \*\*Página de estado (Uptime Kuma):\*\* `http://estado.reservasya.test/status/reservasya`



\---



\## Requisitos Previos



\* \*\*Docker\*\* y \*\*Docker Compose\*\* (v2 o superior) instalados y en ejecución.

\* \*\*Git\*\* para clonar el repositorio.

\* Configuración de resolución local para los subdominios `\*.reservasya.test` apuntando a `127.0.0.1` en el archivo `hosts` del equipo cliente (o uso del DNS interno `172.28.0.2` dentro de la red).



\---



\## Instalación y Despliegue desde Cero



\### 1. Clonar el repositorio

```bash

git clone <URL\_DEL\_REPOSITORIO>

cd reservas-ya

```



\### 2. Configurar las variables de entorno

Crea el archivo `.env` a partir de la plantilla `.env.example` y completa tus credenciales locales (nunca subas `.env` al repositorio):



\* \*\*En Linux / macOS / Git Bash:\*\*

&#x20; ```bash

&#x20; cp .env.example .env

&#x20; ```

\* \*\*En Windows (PowerShell):\*\*

&#x20; ```powershell

&#x20; Copy-Item .env.example .env

&#x20; ```



Variables requeridas en `.env`:

\* `POSTGRES\_DB`: Nombre de la base de datos PostgreSQL.

\* `POSTGRES\_USER`: Usuario de la base de datos.

\* `POSTGRES\_PASSWORD`: Contraseña del usuario de base de datos.

\* `KEYCLOAK\_ADMIN`: Usuario administrador de Keycloak.

\* `KEYCLOAK\_ADMIN\_PASSWORD`: Contraseña del administrador de Keycloak.

\* `PORTAL\_DOMAIN`: `portal.reservasya.test`

\* `API\_DOMAIN`: `api.reservasya.test`

\* `LOGIN\_DOMAIN`: `login.reservasya.test`

\* `STATUS\_DOMAIN`: `estado.reservasya.test`



\### 3. Configurar los nombres locales en el equipo anfitrión

Agrega la siguiente línea al archivo `hosts` de tu sistema operativo (`C:\\Windows\\System32\\drivers\\etc\\hosts` en Windows o `/etc/hosts` en Linux/macOS):



```text

127.0.0.1 portal.reservasya.test api.reservasya.test login.reservasya.test estado.reservasya.test

```



\### 4. Levantar los contenedores

Ejecuta el siguiente comando en la raíz del proyecto:

```bash

docker compose up -d --build

```



\### 5. Verificar el estado de los servicios

Comprueba que los 7 contenedores estén activos y que únicamente `reservas\_nginx\_gateway` publique el puerto `80`:

```bash

docker compose ps

```



\---



\## Endpoints Principales de la API



\* `GET /health` — Verificación de estado del backend.

\* `GET /api/alojamientos` — Lista de alojamientos activos (admite filtro opcional `?zona=Centro`).

\* `GET /api/reservas` — Lista de reservas registradas (requiere cabecera `Authorization: Bearer <token>`).

\* `POST /api/reservas` — Creación de una nueva reserva y descuento de habitaciones disponibles (requiere `Authorization`).

\* `PATCH /api/reservas/{id\_reserva}` — Actualización del estado de una reserva (`pendiente`, `confirmada`, `cancelada`; requiere `Authorization`).

\* `GET /docs` y `GET /openapi.json` — Documentación interactiva y esquema OpenAPI.



\---



\## Estructura del Proyecto



```text

reservas-ya/

├── backend/

│   ├── app/

│   │   └── main.py          # Endpoints FastAPI y lógica de reservas

│   ├── Dockerfile           # Imagen del servicio backend

│   └── requirements.txt     # Dependencias Python

├── db/

│   └── init.sql             # Esquema relacional, restricciones y datos de prueba

├── dns/

│   └── Corefile             # Configuración de zona reservasya.test en CoreDNS

├── nginx/

│   └── nginx.conf           # Proxy inverso por subdominio

├── web/

│   ├── assets/              # Imágenes y recursos estáticos del portal

│   └── index.html           # Cliente web de Reservas Ya

├── .env.example             # Plantilla de variables de entorno (sin secretos)

├── .gitignore               # Exclusión de .env, volúmenes y archivos locales

├── compose.yaml             # Orquestación de todos los servicios

└── README.md                # Guía de instalación y uso

```


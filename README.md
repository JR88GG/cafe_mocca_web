# Café Mocca — Aplicación web (Avance 3)

Aplicación de pastelería y bistro con **backend FastAPI + PostgreSQL** y **frontend HTML/CSS/JS**. Incluye catálogo, carrito, personalización de pasteles, checkout, seguimiento de pedidos, panel de administración, inventario y kárdex.

> Proyecto académico (Progra III). No está pensado para producción: usa datos de demostración y configuración local.

---

## 1. Estado actual

**Funcional y verificable:**

- Login y registro con JWT; rutas de administrador protegidas por rol.
- Catálogo con búsqueda por texto, alérgenos y filtro por categoría.
- Carrito persistente y checkout real (domicilio o retiro).
- Personalización de pasteles con opciones cargadas desde la base de datos.
- Precios, recargos y costo de envío calculados **en el servidor**.
- Seguimiento del pedido con estado, detalle, opciones y totales reales.
- Admin de pedidos: búsqueda, filtro por estado, detalle y cambio de estado con devolución de stock al cancelar.
- Inventario: insumos, movimientos (kárdex), stock de productos y alertas.
- Dashboard con KPIs y últimos pedidos.
- Costo de envío configurable desde la tabla `configuracion`.

**Limitaciones conocidas** (documentadas al final): filtro "Periodo" y "Exportar CSV" son solo interfaz, la receta del producto no persiste, el seguimiento no es en tiempo real y Sugerencias IA es una pantalla estática.

---

## 2. Requisitos

- **Python 3.10 o superior** (probado con 3.11.9).
- **PostgreSQL 12 o superior** (probado con 18.6). Incluye `psql` y pgAdmin.
- Navegador moderno (Chrome, Edge o Firefox).
- Opcional: **VS Code + extensión Live Server** para servir el frontend.

---

## 3. Puesta en marcha (una sola vez)

### 3.1 Clonar el repositorio

```bash
git clone https://github.com/JR88GG/cafe_mocca_web.git
cd cafe_mocca_web
```

Si el PR del avance todavía no está fusionado, usa la rama de integración:

```bash
git checkout integracion
```

### 3.2 Crear el entorno virtual e instalar dependencias

**Windows (PowerShell):**

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
# Si PowerShell bloquea la activación:
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
pip install --upgrade pip
pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 3.3 Crear el rol y la base de datos

Abre **SQL Shell (psql)** desde el menú Inicio (o una terminal con `psql` en el PATH) y conéctate como `postgres`:

```bash
psql -U postgres -h localhost
```

Dentro de `psql`:

```sql
CREATE ROLE cafe_mocca_app LOGIN PASSWORD 'ClaveSegura123';
CREATE DATABASE cafe_mocca WITH ENCODING 'UTF8';
\q
```

- Usa una contraseña **solo con letras y números**. Símbolos como `@`, `/` o `#` rompen la URL de conexión si no se codifican.
- Esa contraseña solo va en tu `.env`; nunca se sube al repositorio.
- **Alternativa con pgAdmin:** crea el rol y la base desde el menú. Ejecuta `CREATE DATABASE` sola en el Query Tool.

### 3.4 Ejecutar el esquema

Desde la raíz del proyecto:

```bash
psql -U postgres -h localhost -d cafe_mocca -v ON_ERROR_STOP=1 -f cafe_mocca_schema.sql
```

Debe terminar con el aviso `Permisos otorgados a cafe_mocca_app`. El esquema crea 20 tablas, la empresa, métodos de pago, horarios, unidades de medida y la configuración base.

> El archivo `cafe_mocca_schema.sql` es la fuente de verdad del esquema y debe estar en la raíz del proyecto. Si no aparece al clonar, pídelo al equipo.

> **Importante:** el rol `cafe_mocca_app` debe existir **antes** de ejecutar el esquema para que se otorguen los permisos. Si lo creaste después, vuelve a ejecutar el bloque de permisos o el esquema completo sobre una base limpia.

### 3.5 Cargar datos de demostración

El esquema no incluye productos ni opciones de personalización. Para probar el flujo completo, carga el seed:

```bash
psql -U postgres -h localhost -d cafe_mocca -v ON_ERROR_STOP=1 -f seed_demo.sql
```

Crea (en una base limpia):

- 5 categorías.
- 15 productos, incluido **Pastel de Arándanos por Encargo** (personalizable).
- 8 opciones globales: tamaños, rellenos y extras.
- 5 insumos con stock para probar el kárdex.
- Stock inicial de 3 productos terminados para probar ventas y devoluciones.

Es idempotente: puedes ejecutarlo varias veces sin duplicar filas.

### 3.6 Configurar el archivo `.env`

Copia el ejemplo y edítalo:

```powershell
# Windows
Copy-Item .env.example .env
```

```bash
# macOS / Linux
cp .env.example .env
```

Contenido mínimo:

```env
DATABASE_URL=postgresql+psycopg2://cafe_mocca_app:ClaveSegura123@localhost:5432/cafe_mocca
SECRET_KEY=PEGA_AQUI_UNA_CLAVE_GENERADA
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGINS=http://localhost:5500,http://127.0.0.1:5500
```

Genera la clave:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

- El prefijo **`postgresql+psycopg2://`** es obligatorio.
- Si tu frontend corre en otro puerto, agrégalo a `CORS_ORIGINS`.
- `.env` está en `.gitignore`: **no lo subas**.

### 3.7 Arrancar la API

Con el entorno virtual activo:

```bash
uvicorn app.main:app --reload
```

Comprueba:

- Documentación interactiva: <http://127.0.0.1:8000/docs>
- Productos: <http://127.0.0.1:8000/productos/>
- Costo de envío: <http://127.0.0.1:8000/configuracion/costo-envio>

```powershell
Invoke-RestMethod http://127.0.0.1:8000/configuracion/costo-envio
# costo_envio_domicilio
# ---------------------
# 2.50
```

### 3.8 Servir el frontend

**Opción A — VS Code (recomendada para el equipo):**

1. Instala la extensión **Live Server**.
2. Clic derecho en `usuarios_vistas/index.html` → **Open with Live Server**.
3. Abre `http://127.0.0.1:5500/usuarios_vistas/index.html`.

**Opción B — sin VS Code:**

Desde la raíz del proyecto (en otra terminal):

```bash
python -m http.server 5500
```

Luego abre:

```text
http://127.0.0.1:5500/usuarios_vistas/index.html
```

> **No abras los HTML con `file://`**: el navegador bloquea `fetch` y las rutas relativas. Usa siempre un servidor local en el puerto 5500.

### 3.9 Crear el usuario administrador

El registro público crea usuarios con rol **cliente**. Para el panel de administración:

1. Entra a <http://127.0.0.1:5500/usuarios_vistas/login.html> → **Crear Cuenta**.
   - O usa `/docs` → `POST /auth/registro`:
     ```json
     {
       "nombre": "Profesor Demo",
       "email": "profesor@ejemplo.com",
       "password": "ClaveSegura123"
     }
     ```
   - El correo debe ir en **minúsculas**.
2. Promueve la cuenta desde `psql`:
   ```sql
   UPDATE usuarios SET rol = 'admin' WHERE email = 'profesor@ejemplo.com';
   ```
3. Cierra sesión y vuelve a entrar. El rol viaja dentro del token; el token anterior sigue diciendo "cliente".
4. Panel de administración: <http://127.0.0.1:5500/admin_vistas/dashboard.html>

---

## 4. Guion de prueba

### 4.1 Como cliente

1. Inicia sesión con una cuenta de cliente (o créala desde `usuarios_vistas/login.html`).
2. Abre el catálogo y busca `pastel` o selecciona la categoría **Pastelería**.
3. Abre **Pastel de Arándanos por Encargo** → **Personalizar**.
4. Elige tamaño, relleno y extras; agrega dedicatoria y notas.
5. Agrega al carrito y revisa el subtotal y el envío.
6. Ve a **Proceder al Pago**:
   - Entrega a domicilio, dirección y método de pago.
   - Confirma el pedido.
7. En **Seguimiento** verás estado, productos, opciones, precio por línea y total.
8. Repite el checkout con **Retiro en tienda**: el envío debe ser `$0.00`.

> Si no hay `?pedido=ID` en la URL, Seguimiento muestra el pedido más reciente del usuario.

### 4.2 Como administrador

1. **Dashboard:** KPIs y últimos pedidos.
2. **Pedidos:**
   - Busca por ID, cliente o teléfono; filtra por estado.
   - Pulsa **Ver detalle** para ver la personalización completa.
   - Cambia el estado: `recibido → en preparación → listo → entregado`.
   - Cancela un pedido para ver la devolución de stock (en los productos con inventario registrado).
3. **Inventario:**
   - Crea un insumo.
   - Registra una compra (entrada) y una merma (salida).
   - Revisa el kárdex y el stock actualizado.
4. **Catálogo:** crea o edita un producto y asígnalo a una categoría.
5. **Costo de envío:** cambia el valor en la base y recarga carrito/checkout:
   ```sql
   UPDATE configuracion SET valor = '3.25' WHERE clave = 'costo_envio_domicilio';
   -- Restaura después:
   UPDATE configuracion SET valor = '2.50' WHERE clave = 'costo_envio_domicilio';
   ```

### 4.3 Reglas que se pueden demostrar

- Los precios, recargos y el envío salen de la base de datos, no del navegador.
- Un producto no personalizable rechaza una personalización (`400`).
- Solo se permite un `tamaño` y un `relleno` por línea; los `extra` pueden ser varios.
- Si no hay stock, el pedido falla con `409` y no descuenta nada.
- Sin token, los endpoints protegidos responden `401`; un cliente en una ruta de admin recibe `403`.
- Un cliente no puede ver pedidos de otro usuario.
- El total siempre cumple `total = subtotal + costo_envio` (restricción en la base).

---

## 5. Estructura del proyecto

```text
cafe_mocca_web/
├── app/                     Backend FastAPI
│   ├── routers/             Endpoints (auth, productos, pedidos, insumos…)
│   ├── services/            Lógica de negocio (pedidos, inventario, configuración)
│   ├── models.py            Modelos SQLAlchemy
│   ├── schemas.py           Validación Pydantic
│   ├── database.py          Conexión y sesiones
│   ├── dependencies.py      Autenticación y roles
│   └── main.py              Punto de entrada de la API
├── usuarios_vistas/         Frontend del cliente
├── admin_vistas/            Frontend del administrador
├── js/                      Lógica del frontend
├── css/                     Estilos
├── img/                     Imágenes
├── data/                    JSON de respaldo si la API no está disponible
├── cafe_mocca_schema.sql    Esquema de PostgreSQL (fuente de verdad)
├── seed_demo.sql            Datos de demostración
├── requirements.txt
└── .env.example
```

---

## 6. Problemas comunes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `Falta SECRET_KEY en tu archivo .env` | No existe `.env` o está vacío | Crea `.env` desde `.env.example` y genera la clave (3.6). |
| `No module named 'psycopg'` | URL sin `+psycopg2` | Usa `postgresql+psycopg2://...`. |
| `password authentication failed` | Contraseña distinta o con símbolos | Usa una clave alfanumérica y actualízala en `.env` y en PostgreSQL. |
| `connection refused` | PostgreSQL apagado o en otro puerto | Inicia el servicio; el puerto por defecto es `5432`. |
| `relation "usuarios" does not exist` | Base equivocada o esquema no ejecutado | Conéctate a `cafe_mocca` y ejecuta el esquema (3.4). |
| `permission denied for table ...` | El rol se creó después del esquema | Reejecuta el bloque de permisos o el esquema sobre una base limpia. |
| El script dice "ya existe" | La base no estaba vacía | Reinicia la base (sección 7) y vuelve a ejecutar. |
| Error de CORS en el navegador | El frontend no corre en el puerto 5500 | Usa el puerto 5500 o agrégalo a `CORS_ORIGINS` y reinicia la API. |
| `401` o `403` inesperado | Sin sesión o rol cliente | Inicia sesión; para admin, promueve y vuelve a entrar. |
| `429 Too Many Requests` | Límite de 5 intentos por minuto en login | Espera un minuto. |
| Las imágenes no cargan | Abriste el HTML con `file://` | Sirve el frontend con Live Server o `http.server`. |
| El puerto 5500 está ocupado | Otro servidor o instancia | Usa otro puerto y actualiza `CORS_ORIGINS`. |

---

## 7. Reiniciar la base de datos (solo desarrollo)

Si necesitas empezar de cero, **esto borra todos los datos**:

```sql
DROP SCHEMA public CASCADE;
CREATE SCHEMA public;
```

Luego vuelve a ejecutar `cafe_mocca_schema.sql` y `seed_demo.sql`.

También puedes eliminar y recrear la base desde `psql`:

```sql
DROP DATABASE cafe_mocca;
CREATE DATABASE cafe_mocca WITH ENCODING 'UTF8';
```

---

## 8. Limitaciones conocidas

- El filtro **Periodo** del admin de pedidos es solo visual; filtra por texto y estado.
- **Exportar CSV** muestra un aviso, pero no genera el archivo.
- La **receta** del producto en el catálogo admin agrega líneas a la tabla, pero no se guarda en la base.
- El **carrito** no lista las opciones elegidas; el seguimiento sí lo hace.
- El **seguimiento** no es en tiempo real: hay que recargar o pulsar "Actualizar".
- **Sugerencias IA** es una pantalla informativa con datos de ejemplo.
- No hay suite de pruebas automatizadas (`pytest`); la verificación es manual.

---

## 9. Seguridad y datos

- `.env`, `venv/`, `__pycache__/` y archivos locales están en `.gitignore`.
- Nunca subas contraseñas reales, tokens ni el `.env`.
- Las cuentas y contraseñas de este README son de demostración.
- El login tiene límite de 5 intentos por minuto.
- Los errores internos no se exponen al frontend.

---

## 10. Equipo y flujo de trabajo

- **Rama de integración:** `integracion`.
- **Rama estable:** `main` (recibe los avances por Pull Request).
- Antes de trabajar: `git pull` de la rama correspondiente.
- Para cambios: crea una rama (`feature/nombre`), haz commits pequeños y abre un PR hacia `integracion`.
- No commitees `.env`, `venv/`, `__pycache__/` ni archivos de log locales.

**Equipo:** Herber, Jaime y Rodrigo.

---

## 11. Archivos clave

| Archivo | Para qué sirve |
|---|---|
| `cafe_mocca_schema.sql` | Crea todas las tablas, restricciones y datos base. |
| `seed_demo.sql` | Carga categorías, productos, opciones e insumos de demostración. |
| `.env.example` | Plantilla de configuración local. |
| `app/main.py` | Punto de entrada de la API. |
| `js/config.js` | URL de la API y ruta de login. |
| `js/ui.js` | Lógica de las pantallas del cliente y del admin. |

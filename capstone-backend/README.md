# Capstone Project - FastAPI Application

Este proyecto está desarrollado con FastAPI y utiliza Docker y Alembic para la configuración del entorno y las migraciones de base de datos. El objetivo principal de este proyecto es crear una plataforma interactiva para la gestión y consulta de teléfonos móviles. Los usuarios podrán explorar distintos modelos de teléfonos, comparando sus especificaciones clave, como la cámara, el rendimiento, la batería y otras características importantes. De esta forma, la aplicación facilita a los usuarios la toma de decisiones informadas al elegir un nuevo dispositivo móvil.

La elección de trabajar con teléfonos como tema del proyecto se debe a mi conocimiento y experiencia en el área. Al tener un gran interés en los dispositivos móviles, especialmente en sus especificaciones y rendimiento, me resulta fácil identificar errores o inconsistencias en los datos. Esto también permite crear un sistema que refleje de manera precisa y detallada las características de los teléfonos, proporcionando un valor real a los usuarios que buscan información confiable y bien organizada.

Además, la aplicación está diseñada para permitir búsquedas y filtros eficientes, con el objetivo de mejorar la experiencia de los usuarios al explorar diferentes modelos y características de teléfonos. Este enfoque modular permite escalabilidad y facilidad de mantenimiento para futuros desarrollos.

## Requisitos

Asegúrate de tener las siguientes herramientas instaladas:

- Python 3.x
- Docker
- Docker Compose
- Alembic
- pytest (para ejecutar pruebas)

## Configuración del Entorno

Sigue estos pasos para configurar el entorno de desarrollo y la base de datos.

### 1. Crear un entorno virtual

```bash
python -m venv environment
```

### 2. Activar el entorno virtual

- En Linux/macOS:

```bash
source environment/bin/activate
```

- En Windows:

```bash
.\environment\Scripts\activate
```

### 3. Instalar dependencias locales (opcional)

```bash
pip install -r requirements.txt
```

### 4. Crear red Docker compartida (solo una vez)

```bash
docker network create capstone-net
```

### 5. Levantar entorno en segundo plano

```bash
docker-compose up -d --build
```

### 6. Aplicar migraciones con Alembic

```bash
docker-compose exec api alembic upgrade head
```

Si necesitas crear una nueva migración:

```bash
docker-compose exec api alembic revision --autogenerate -m "mensaje"
```

### 7. Acceder a la aplicación y documentación

La API estará disponible en:

```
http://localhost:8080/docs
```

---

## Ejecutar Pruebas

```bash
pytest tests/
pytest --cov=app tests/
```

---

## Estructura del Proyecto

- `app/`: Lógica principal de negocio y rutas FastAPI
- `features/`: Módulos por dominio (auth, chat, etc)
- `core/`: Configuración global (DB, settings)
- `crosscutting/`: Logging y aspectos transversales
- `embedding/`: Generación y almacenamiento de embeddings
- `querying/`: Consultas a ChromaDB y servicios externos
- `tests/`: Pruebas por módulo (con misma estructura)
- `alembic/`: Migraciones de base de datos

---

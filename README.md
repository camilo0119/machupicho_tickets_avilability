# Bot de Entradas Machu Picchu 🏞️

Este bot verifica automáticamente la disponibilidad de entradas para Machu Picchu en la fecha deseada (por defecto 10/01/2026).

## 🚀 Cómo usarlo

### Opción 1: Ejecutar en tu computadora (Local)

1.  **Instalar Python**: Asegúrate de tener Python instalado.
2.  **Instalar dependencias**:
    ```bash
    pip install -r requirements.txt
    playwright install chromium
    ```
3.  **Configurar variables de entorno (Opcional)**:
    Puedes editar el archivo `machu_picchu_bot.py` directamente o configurar las variables de entorno para tu correo.
4.  **Ejecutar el bot**:
    ```bash
    ./venv/bin/python machu_picchu_bot.py --once
    ```
    El bot se ejecutará en un bucle infinito, revisando cada hora.

### Opción 2: Ejecutar GRATIS en la nube (GitHub Actions) ☁️

Esta es la mejor opción para que el bot funcione 24/7 sin tener tu computadora encendida.

1.  **Crear un repositorio en GitHub**:
    *   Ve a [GitHub.com](https://github.com) y crea un nuevo repositorio (público o privado).
2.  **Subir los archivos**:
    *   Sube todos los archivos de esta carpeta a tu nuevo repositorio.
3.  **Configurar los Secretos (Para el correo)**:
    *   Ve a la pestaña **Settings** (Configuración) de tu repositorio.
    *   En el menú lateral, busca **Secrets and variables** > **Actions**.
    *   Haz clic en **New repository secret** y agrega los siguientes secretos:
        *   `EMAIL_SENDER`: Tu correo de Gmail.
        *   `EMAIL_PASSWORD`: Tu "Contraseña de Aplicación" de Gmail (No tu contraseña normal). [Guía para obtenerla](https://support.google.com/accounts/answer/185833?hl=es).
        *   `EMAIL_RECEIVER`: El correo donde quieres recibir la alerta.
4.  **¡Listo!**:
    *   El bot se ejecutará automáticamente **cada hora**.
    *   Puedes ver el estado en la pestaña **Actions** de tu repositorio.
    *   También puedes ejecutarlo manualmente desde la pestaña Actions haciendo clic en "Run workflow".

## ⚙️ Configuración

Para cambiar la fecha o el número de entradas, edita las variables al inicio del archivo `machu_picchu_bot.py`:

```python
TARGET_DATE = "10/01/2026"
REQUIRED_TICKETS = 2
```

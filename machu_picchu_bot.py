import time
import os
import sys
import smtplib
from email.message import EmailMessage
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

# Cargar variables del archivo .env (si existe)
load_dotenv()

# --- CONFIGURATION ---
TARGET_DATE = "10/01/2026"  # DD/MM/YYYY
REQUIRED_TICKETS = 2
# Check interval in seconds (only used if running in loop mode)
CHECK_INTERVAL = 3600 

# Environment variables are better for servers
# YA NO hay datos sensibles aquí. El código los buscará en las Variables de Entorno (Secretos)
EMAIL_SENDER = os.environ.get("EMAIL_SENDER")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD")
# Separa múltiples correos con comas
EMAIL_RECEIVER = os.environ.get("EMAIL_RECEIVER")

def send_email_notification(subject, body):
    """Envía una notificación por correo electrónico a múltiples destinatarios."""
    # Verificamos que las variables existan
    if not EMAIL_SENDER or not EMAIL_PASSWORD or not EMAIL_RECEIVER:
        print("⚠️ Configuración de correo faltante. Asegúrate de configurar los Secretos (GitHub) o Variables de Entorno (Local).")
        return

    receivers = [r.strip() for r in EMAIL_RECEIVER.split(',')]

    msg = EmailMessage()
    msg.set_content(body)
    msg['Subject'] = subject
    msg['From'] = EMAIL_SENDER
    msg['To'] = ", ".join(receivers)

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(EMAIL_SENDER, EMAIL_PASSWORD)
            smtp.send_message(msg)
        print(f"✅ ¡Correo enviado exitosamente a: {', '.join(receivers)}!")
    except Exception as e:
        print(f"❌ Error enviando correo: {e}")

def check_availability():
    with sync_playwright() as p:
        # Headless=True for servers/background
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        try:
            print(f"🔍 Verificando disponibilidad para {TARGET_DATE}...")
            page.goto("https://tuboleto.cultura.pe/llaqta_machupicchu", timeout=60000)
            
            # Esperar a que cargue el botón del calendario
            page.wait_for_selector("button[aria-label='Open calendar']", timeout=30000)
            page.click("button[aria-label='Open calendar']")
            
            # Lógica para navegar al mes correcto
            target_day, target_month, target_year = TARGET_DATE.split('/')
            
            # Intentar navegar hasta el año/mes deseado
            while True:
                period_btn = page.locator("button.mat-calendar-period-button")
                period_text = period_btn.text_content().strip().upper() # Ej: "NOV. 2025"
                
                meses_es = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]
                mes_target_str = meses_es[int(target_month) - 1]

                if target_year in period_text and mes_target_str in period_text:
                    break
                
                next_btn = page.locator("button.mat-calendar-next-button")
                if next_btn.is_enabled():
                    next_btn.click()
                    time.sleep(0.5)
                else:
                    print(f"⚠️ Aún no se puede navegar a {target_month}/{target_year}. El calendario está cerrado.")
                    return False

            # Seleccionar el día
            # Usamos .first porque a veces pueden aparecer duplicados fantasmas en transiciones
            day_cell = page.locator(f"button.mat-calendar-body-cell:has-text(' {int(target_day)} ')").first
            
            if day_cell.count() > 0:
                # Verificar si está habilitado antes de hacer click
                # El log de error mostró que tiene la clase 'mat-calendar-body-disabled'
                class_attr = day_cell.get_attribute("class") or ""
                if "mat-calendar-body-disabled" in class_attr:
                    print(f"🔒 El día {TARGET_DATE} aparece en el calendario pero está BLOQUEADO (Aún no a la venta).")
                    return False
                
                day_cell.click()
            else:
                print(f"⚠️ El día {target_day} no aparece en el calendario.")
                return False
            
            # Seleccionar Circuito y Ruta
            print("📅 Fecha seleccionada. Eligiendo circuito...")
            page.click("mat-select#mat-select-0")
            page.locator("mat-option").first.click()
            time.sleep(1)
            
            page.click("mat-select#mat-select-2")
            page.locator("mat-option").first.click()
            
            # Esperar a que cargue la disponibilidad
            time.sleep(3)
            
            # Aquí asumimos éxito si llegamos a este punto
            msg = f"¡El calendario para {TARGET_DATE} parece estar abierto! Revisa la página: https://tuboleto.cultura.pe/llaqta_machupicchu"
            print(msg)
            send_email_notification("¡Alerta Machu Picchu!", msg)
            return True

        except Exception as e:
            print(f"❌ Ocurrió un error durante la verificación: {e}")
            return False
        finally:
            browser.close()

if __name__ == "__main__":
    # Check if running in "single run" mode (good for Cron/GitHub Actions)
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        print("🚀 Ejecutando una sola vez...")
        check_availability()
    else:
        print("🤖 Iniciando Bot de Monitoreo (Bucle Infinito)...")
        print(f"Revisando cada {CHECK_INTERVAL} segundos.")
        while True:
            found = check_availability()
            if found:
                print("🎉 ¡Objetivo encontrado! Deteniendo bot.")
                break
            print(f"⏳ Esperando {CHECK_INTERVAL} segundos...")
            time.sleep(CHECK_INTERVAL)

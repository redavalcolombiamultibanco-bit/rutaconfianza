"""Configuraciones de entorno para Ruta Confianza."""
from datetime import date
from pathlib import Path
import os
import secrets
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent


def _navidad_activa():
    """Indica si la animacion navidena temporal debe mostrarse.

    Es una decoracion de temporada: se activa sola del 1 de diciembre al
    6 de enero y queda apagada el resto del ano, sin necesidad de tocar el
    codigo cuando pasen las fiestas. La variable NAVIDAD_ANIMACION permite
    forzarla (1/true/si) o desactivarla (0/false/no) en cualquier momento.
    """
    valor = os.getenv("NAVIDAD_ANIMACION", "").strip().lower()
    if valor in {"1", "true", "si", "yes"}:
        return True
    if valor in {"0", "false", "no"}:
        return False
    hoy = date.today()
    return hoy.month == 12 or (hoy.month == 1 and hoy.day <= 6)


def _cors_origins():
    """Devuelve los origenes permitidos para Socket.IO.

    Si no se configura nada se deja `None`, que en Flask-SocketIO significa
    mismo origen (la opcion segura). Solo se abre a otros dominios si se
    define explicitamente SOCKETIO_CORS_ALLOWED_ORIGINS.
    """
    raw = os.getenv("SOCKETIO_CORS_ALLOWED_ORIGINS", "").strip()
    if not raw or raw == "*":
        return None
    if raw == "self":
        return None
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'ruta_exacta.db'}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_AS_ASCII = False
    JSON_SORT_KEYS = False
    MAX_CONTENT_LENGTH = 64 * 1024 * 1024
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "app" / "static" / "uploads"))
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
    BACKUP_FOLDER = os.getenv("BACKUP_FOLDER", str(BASE_DIR / "respaldos"))
    # Respaldo automatico: se crea una copia cada BACKUP_INTERVALO_HORAS horas y
    # se conservan solo las ultimas BACKUP_RETENCION copias automaticas (las
    # copias manuales nunca se borran solas).
    BACKUP_AUTOMATICO = os.getenv("BACKUP_AUTOMATICO", "1").strip().lower() not in {"0", "false", "no"}
    BACKUP_INTERVALO_HORAS = float(os.getenv("BACKUP_INTERVALO_HORAS", "24"))
    BACKUP_RETENCION = int(os.getenv("BACKUP_RETENCION", "7"))
    SOCKETIO_ASYNC_MODE = os.getenv("SOCKETIO_ASYNC_MODE", "threading")
    SOCKETIO_CORS_ALLOWED_ORIGINS = _cors_origins()
    # Endurecimiento de la cookie de sesion: no accesible por JavaScript y sin
    # envio entre sitios. `Secure` se activa en produccion (HTTPS).
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = True
    APP_NAME = "Ruta Confianza"
    COMPANY_NAME = "Ruta Confianza"
    BRAND_LOGO = "images/logo-ruta-confianza.jpg"
    # Decoracion navidena temporal de la pagina principal (ver _navidad_activa).
    NAVIDAD_ANIMACION = _navidad_activa()
    MAP_DEFAULT_LAT = float(os.getenv("MAP_DEFAULT_LAT", "5.33775"))
    MAP_DEFAULT_LNG = float(os.getenv("MAP_DEFAULT_LNG", "-72.39586"))
    MAP_DEFAULT_ZOOM = int(os.getenv("MAP_DEFAULT_ZOOM", "14"))
    CONTACT_LOCATION = os.getenv("CONTACT_LOCATION", "Yopal, Casanare, Colombia")
    CONTACT_HOURS = os.getenv("CONTACT_HOURS", "Lunes a sabado, 6:00 a.m. a 6:00 p.m.")
    CONTACT_PHONE = os.getenv("CONTACT_PHONE", "")
    CONTACT_WHATSAPP = os.getenv("CONTACT_WHATSAPP", "3013444105")
    CONTACT_EMAIL = os.getenv("CONTACT_EMAIL", "")
    # --- SEO e indexacion en buscadores ---
    # Si esta vacio se deduce del dominio de la peticion (util en Render).
    SITE_URL = os.getenv("SITE_URL") or os.getenv("RENDER_EXTERNAL_URL", "")
    SITE_DESCRIPTION = os.getenv(
        "SITE_DESCRIPTION",
        "Ruta Confianza es la plataforma de transporte escolar con seguimiento GPS en vivo, "
        "control de asistencia y comunicacion directa con las familias en Yopal, Casanare.",
    )
    SITE_KEYWORDS = os.getenv(
        "SITE_KEYWORDS",
        "transporte escolar Yopal, ruta escolar Casanare, seguimiento GPS escolar, "
        "portal de padres ruta escolar, app conductor ruta escolar",
    )
    SOCIAL_IMAGE = os.getenv("SOCIAL_IMAGE", "images/portada-ruta-escolar-1.jpg")
    # Codigo de verificacion de Google Search Console (metodo etiqueta HTML).
    GOOGLE_SITE_VERIFICATION = os.getenv("GOOGLE_SITE_VERIFICATION", "")
    # Metodo alterno: archivo HTML de verificacion en la raiz del sitio.
    GOOGLE_SITE_VERIFICATION_HTML = os.getenv("GOOGLE_SITE_VERIFICATION_HTML", "")


class DevelopmentConfig(Config):
    DEBUG = True
    # En local se trabaja sobre HTTP, por eso la cookie no puede ser Secure.
    SECRET_KEY = os.getenv("SECRET_KEY", "ruta-confianza-dev-key")
    SESSION_COOKIE_SECURE = False


class ProductionConfig(Config):
    DEBUG = False
    # Nunca se usa la clave de desarrollo en produccion: si no hay SECRET_KEY
    # se genera una aleatoria por proceso (las sesiones se reinician al
    # reiniciar el servicio, pero jamas queda una clave publica conocida).
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    SESSION_COOKIE_SECURE = True

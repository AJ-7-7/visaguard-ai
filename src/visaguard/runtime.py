"""Build provider services explicitly; importing modules makes no network requests."""

from visaguard.config import Settings
from visaguard.durable import MemoryNotificationStore, PostgresNotificationStore
from visaguard.notifications import NotificationService
from visaguard.providers import ResendProvider, SimulatedChannel, sms_provider


def build_service(config: Settings, *, persistent=False, live=False):
    if persistent:
        if not config.persistent_ready:
            raise ValueError("DATABASE_URL and a separate KEY_DATABASE_URL are required.")
        store = PostgresNotificationStore(config.database_url, config.key_database_url)
    else:
        store = MemoryNotificationStore()
    providers = (
        {"email": ResendProvider(config), "sms": sms_provider(config)}
        if live
        else {"email": SimulatedChannel("email"), "sms": SimulatedChannel("sms")}
    )
    return NotificationService(store, providers, live=live, sms_enabled=config.sms_enabled)

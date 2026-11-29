from app.config import get_settings


def test_localwp_host_disables_ssl_verification_by_default(monkeypatch):
    monkeypatch.setenv("WOOCOMMERCE_STORE_URL", "https://producthub-store.local")
    monkeypatch.setenv("WOOCOMMERCE_CONSUMER_KEY", "ck_test_key")
    monkeypatch.setenv("WOOCOMMERCE_CONSUMER_SECRET", "cs_test_secret")
    monkeypatch.delenv("WOOCOMMERCE_SSL_VERIFY", raising=False)

    settings = get_settings()

    assert settings["configured"] is True
    assert settings["verify_ssl"] is False


def test_public_https_host_keeps_ssl_verification_enabled_by_default(monkeypatch):
    monkeypatch.setenv("WOOCOMMERCE_STORE_URL", "https://shop.example.com")
    monkeypatch.setenv("WOOCOMMERCE_CONSUMER_KEY", "ck_test_key")
    monkeypatch.setenv("WOOCOMMERCE_CONSUMER_SECRET", "cs_test_secret")
    monkeypatch.delenv("WOOCOMMERCE_SSL_VERIFY", raising=False)

    settings = get_settings()

    assert settings["configured"] is True
    assert settings["verify_ssl"] is True


def test_explicit_ssl_setting_overrides_host_default(monkeypatch):
    monkeypatch.setenv("WOOCOMMERCE_STORE_URL", "https://producthub-store.local")
    monkeypatch.setenv("WOOCOMMERCE_CONSUMER_KEY", "ck_test_key")
    monkeypatch.setenv("WOOCOMMERCE_CONSUMER_SECRET", "cs_test_secret")
    monkeypatch.setenv("WOOCOMMERCE_SSL_VERIFY", "true")

    settings = get_settings()

    assert settings["verify_ssl"] is True

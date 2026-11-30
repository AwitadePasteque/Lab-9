import os
import pytest
import pytest_html
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

CHROMEDRIVER_PATH = "C:\\Web1\\drivers\\chromedriver.exe"


@pytest.fixture
def driver():
    """Crea el navegador para cada prueba."""
    options = Options()
    if os.environ.get("CI"):
        # En GitHub Actions no hay pantalla: se usa modo headless
        options.add_argument("--headless=new")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--remote-debugging-port=9222")
        options.add_argument("--window-size=1920,1080")

    # En tu PC usa el chromedriver local; en CI Selenium lo descarga solo
    if os.path.exists(CHROMEDRIVER_PATH):
        service = Service(CHROMEDRIVER_PATH)
    else:
        service = Service()

    driver = webdriver.Chrome(service=service, options=options)
    driver.maximize_window()
    yield driver
    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Captura de pantalla automática cuando una prueba falla."""
    outcome = yield
    report = outcome.get_result()
    extras = getattr(report, "extra", [])

    if report.when == "call" and report.failed:
        driver = item.funcargs.get("driver")
        if driver:
            screenshot = driver.get_screenshot_as_base64()
            html = (
                f'<div><img src="data:image/png;base64,{screenshot}" '
                f'alt="screenshot" style="width:304px;height:228px;" '
                f'onclick="window.open(this.src)" align="right"/></div>'
            )
            extras.append(pytest_html.extras.html(html))

    report.extra = extras

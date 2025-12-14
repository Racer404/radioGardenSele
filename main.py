from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time


TRIGGER_URL = "http://localhost:12450/room/1081000"
RADIO_URL = "https://radio.garden/balloon-ride"
TRIGGERS = {"tpr", "go", "fly", "ride", "TPR", "GO", "FLY", "RIDE", "tpr ", "go ", "fly ", "ride ", "TPR ", "GO ",
                 "FLY ", "RIDE ", "Tpr", "Go", "Fly", "Ride", "Tpr ", "Go ", "Fly ", "Ride "}


def create_driver(headless=False):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    return webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options,
    )


def main():
    # Driver A: headless trigger listener
    trigger_driver = create_driver(headless=True)
    trigger_driver.get(TRIGGER_URL)

    # Driver B: visible radio controller
    options = webdriver.ChromeOptions()
    options.add_experimental_option(
        "debuggerAddress", "127.0.0.1:9222"
    )

    radio_driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options,
    )

    print("Trigger headless, radio visible. Listening...\n")

    while True:
        messages = trigger_driver.find_elements(
            By.CSS_SELECTOR,
            "yt-live-chat-text-message-renderer"
        )

        for msg in messages:
            try:
                span = msg.find_element(By.CSS_SELECTOR, "#message span")
                text = span.text.strip().lower()

                if text in TRIGGERS:
                    print("Trigger detected")

                    # consume
                    trigger_driver.execute_script(
                        "arguments[0].innerText = 'USED'", span
                    )

                    # click radio button
                    wait = WebDriverWait(radio_driver, 10)
                    button = wait.until(
                        EC.element_to_be_clickable(
                            (By.CSS_SELECTOR, "button[class*='takeRideButton']")
                        )
                    )
                    button.click()

            except Exception:
                pass

        time.sleep(0.3)


if __name__ == "__main__":
    main()

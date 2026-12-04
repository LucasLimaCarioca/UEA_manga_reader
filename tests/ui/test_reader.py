from time import time
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
import requests
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


FIXTURE_FOLDER = "serie-sintetica"
FIXTURE_HTML = "capitulo-sintetico.html"
FIXTURE_PATH = f"/host-data/manga-library/{FIXTURE_FOLDER}/{FIXTURE_HTML}"
CAT = "猫"
BOOK = "本"
HTTP_TIMEOUT = 10
UI_TIMEOUT = 15
HISTORY_LIST = (
    By.XPATH,
    "//span[starts-with(normalize-space(.), 'History (')]/../following-sibling::div[1]",
)
IMAGE = (By.CSS_SELECTOR, ".pageContainer img")


@pytest.fixture
def series_id(api_url):
    response = requests.post(
        f"{api_url}/series", json={"title": f"UEA UI {uuid4()}"}, timeout=HTTP_TIMEOUT
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["success"] is True
    return body["id"]


@pytest.fixture
def prepared_reader(browser, frontend_url, api_url, series_id):
    imported = requests.post(
        f"{frontend_url}/api/import",
        json={"sourceHtmlPath": FIXTURE_PATH, "seriesId": series_id},
        timeout=HTTP_TIMEOUT,
    )
    assert imported.status_code == 200, imported.text

    chapter_id = str(uuid4())
    created = requests.post(
        f"{api_url}/chapters",
        json={
            "id": chapter_id,
            "series_id": series_id,
            "chapter_number": 1,
            "title": "Capítulo sintético",
            "file_path": imported.json()["webPath"],
            "page_count": 1,
            "added_date": int(time() * 1000),
        },
        timeout=HTTP_TIMEOUT,
    )
    assert created.status_code == 201, created.text
    assert created.json() == {"success": True, "id": chapter_id}
    browser.get(f"{frontend_url}/?chapter={chapter_id}")
    return browser


def wait_for_history_count(browser, count):
    heading = (By.XPATH, f"//span[normalize-space(.)='History ({count})']")
    WebDriverWait(browser, UI_TIMEOUT).until(EC.visibility_of_element_located(heading))


def history_texts(browser):
    history_list = browser.find_element(*HISTORY_LIST)
    return [text.text for text in history_list.find_elements(By.XPATH, "./div/div[1]")]


def click_ocr_region(browser, series_id, expected_text):
    reader = (
        By.CSS_SELECTOR,
        f'iframe[title="Mokuro Manga Reader"][src^="/library/{series_id}/"][src$="/{FIXTURE_HTML}"]',
    )
    region = (
        By.XPATH,
        "//div[contains(concat(' ', normalize-space(@class), ' '), ' textBox ') "
        f"and @data-wired='1'][p[normalize-space(.)='{expected_text}']]",
    )
    wait = WebDriverWait(browser, UI_TIMEOUT)
    wait.until(EC.frame_to_be_available_and_switch_to_it(reader))
    try:
        image = wait.until(EC.visibility_of_element_located(IMAGE))
        wait.until(
            lambda driver: driver.execute_script(
                "return arguments[0].complete && arguments[0].naturalWidth > 0 "
                "&& arguments[0].naturalHeight > 0;",
                image,
            ),
            "A imagem do capítulo não carregou.",
        )
        wait.until(EC.element_to_be_clickable(region)).click()
    finally:
        browser.switch_to.default_content()


def access_clipboard(browser, text=None):
    result = browser.execute_async_script(
        """
        const [text, done] = arguments;
        const operation = text === null
            ? navigator.clipboard.readText()
            : navigator.clipboard.writeText(text);
        operation.then(value => done({value}), error => done({error: String(error)}));
        """,
        text,
    )
    assert "error" not in result, result["error"]
    return result.get("value")


def click_text(wait, tag, label):
    locator = (By.XPATH, f"//{tag}[normalize-space(text())='{label}']")
    wait.until(EC.element_to_be_clickable(locator)).click()


def test_ui_01_import_and_open_chapter(browser, frontend_url, series_id):
    browser.get(f"{frontend_url}/series/{series_id}")
    wait = WebDriverWait(browser, UI_TIMEOUT)
    click_text(wait, "button", "Add First Chapter")
    click_text(wait, "button", "Browse mounted files")
    click_text(wait, "div", FIXTURE_FOLDER)
    click_text(wait, "div", FIXTURE_HTML)

    chapter_title = "Capítulo importado UEA"
    title = wait.until(EC.element_to_be_clickable((By.ID, "chapter-title")))
    title.clear()
    title.send_keys(chapter_title)
    click_text(wait, "button", "Import Chapter")

    chapter_link = (
        By.XPATH,
        f"//span[normalize-space(.)='{chapter_title}']"
        "/ancestor::div[.//a[starts-with(@href, '/?chapter=')]][1]"
        "//a[starts-with(@href, '/?chapter=') and normalize-space(.)='Start Reading']",
    )
    modal_heading = (By.XPATH, "//h2[normalize-space(.)='Add New Chapter']")
    wait.until(EC.visibility_of_element_located(chapter_link))
    wait.until(EC.invisibility_of_element_located(modal_heading))
    wait.until(EC.element_to_be_clickable(chapter_link)).click()

    click_ocr_region(browser, series_id, CAT)
    wait_for_history_count(browser, 1)
    assert history_texts(browser) == [CAT]


def test_ui_02_copy_ocr_history_entry(prepared_reader, frontend_url, series_id):
    browser = prepared_reader
    url = urlsplit(frontend_url)
    browser.execute_cdp_cmd(
        "Browser.grantPermissions",
        {
            "origin": f"{url.scheme}://{url.netloc}",
            "permissions": ["clipboardReadWrite", "clipboardSanitizedWrite"],
        },
    )
    click_ocr_region(browser, series_id, CAT)
    wait_for_history_count(browser, 1)
    assert history_texts(browser) == [CAT]

    # Start from different clipboard content so an old copy cannot pass the test.
    initial_clipboard = f"UEA {uuid4()}"
    access_clipboard(browser, initial_clipboard)
    assert access_clipboard(browser) == initial_clipboard

    history_list = browser.find_element(*HISTORY_LIST)
    entry = history_list.find_element(By.XPATH, f"./div[div[1][normalize-space(.)='{CAT}']]")
    ActionChains(browser).move_to_element(entry).perform()
    copy_button = entry.find_element(By.CSS_SELECTOR, "button[title='Copy']")
    wait = WebDriverWait(browser, UI_TIMEOUT)
    wait.until(EC.element_to_be_clickable(copy_button)).click()
    wait.until(lambda driver: access_clipboard(driver) == CAT, f"O Copy não gravou {CAT!r} no clipboard.")


def test_ui_03_clear_ocr_history(prepared_reader, series_id):
    browser = prepared_reader
    wait_for_history_count(browser, 0)
    assert history_texts(browser) == []

    click_ocr_region(browser, series_id, CAT)
    wait_for_history_count(browser, 1)
    click_ocr_region(browser, series_id, BOOK)
    wait_for_history_count(browser, 2)
    assert sorted(history_texts(browser)) == sorted([CAT, BOOK])

    history_list = browser.find_element(*HISTORY_LIST)
    clear_button = history_list.find_element(By.XPATH, "../div[1]/button[normalize-space(.)='Clear']")
    WebDriverWait(browser, UI_TIMEOUT).until(EC.element_to_be_clickable(clear_button)).click()

    wait_for_history_count(browser, 0)
    assert history_texts(browser) == []
    assert CAT not in history_list.text
    assert BOOK not in history_list.text

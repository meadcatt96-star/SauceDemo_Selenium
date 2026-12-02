import os
import pytest  
from selenium import webdriver  # webdriver = controls the browser
from selenium.webdriver.common.by import By  # By = how to find an element (ID, CSS, XPath...)
from selenium.webdriver.support.ui import WebDriverWait  # waits until something is true
from selenium.webdriver.support import expected_conditions as EC  # ready-made conditions to wait for

@pytest.fixture  # a fixture = before each test
def driver():  # creates the browser
    options = webdriver.ChromeOptions()  # settings for Chrome
    if os.getenv("CI"):  # only on GitHub Actions 
        options.add_argument("--headless=new")  # run Chrome without a window
        options.add_argument("--window-size=1920,1080")  # a normal desktop screen size
    driver = webdriver.Chrome(options=options)  # open Chrome with these settings  
    driver.get("https://www.saucedemo.com/")  
    yield driver  # give the browser to the test
    driver.quit()  


def test_f01_valid_login(driver):  
    driver.find_element(By.ID, "user-name").send_keys("standard_user")  
    driver.find_element(By.ID, "password").send_keys("secret_sauce")  
    driver.find_element(By.ID, "login-button").click()  
    items = WebDriverWait(driver, 10).until(  # wait up to 10 s...
        EC.presence_of_all_elements_located((By.CLASS_NAME, "inventory_item"))  # ...until the product cards exist, and return them
    )
    items = driver.find_elements(By.CLASS_NAME, "inventory_item")  # find ALL product cards
    assert len(items) == 6


def test_f02_empty_username(driver):  
    driver.find_element(By.ID, "password").send_keys("secret_sauce")  
    driver.find_element(By.ID, "login-button").click()  
    error = driver.find_element(By.CSS_SELECTOR, '[data-test="error"]')  
    assert error.text == "Epic sadface: Username is required"  


def test_backpack_visible_xpath(driver):  # XPath example
    driver.find_element(By.ID, "user-name").send_keys("standard_user")  
    driver.find_element(By.ID, "password").send_keys("secret_sauce")  
    driver.find_element(By.ID, "login-button").click()  
    backpack = WebDriverWait(driver, 10).until(  
        EC.visibility_of_element_located((By.XPATH, "//div[text()='Sauce Labs Backpack']"))  # ...found by XPath
    )
    assert backpack.is_displayed()  

def test_f08_locked_out_user(driver):  
    driver.find_element(By.ID, "user-name").send_keys("locked_out_user")  
    driver.find_element(By.ID, "password").send_keys("secret_sauce")  
    driver.find_element(By.ID, "login-button").click()  
    error = WebDriverWait(driver, 10).until(  
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-test="error"]'))  
    )
    assert error.text == "Epic sadface: Sorry, this user has been locked out."  
    assert "inventory.html" not in driver.current_url  


def test_f19_add_all_6_products(driver):  
    driver.find_element(By.ID, "user-name").send_keys("standard_user")  
    driver.find_element(By.ID, "password").send_keys("secret_sauce")  
    driver.find_element(By.ID, "login-button").click()  # click Login
    WebDriverWait(driver, 10).until(EC.url_contains("inventory.html"))

    WebDriverWait(driver, 10).until(  # wait until the Products page is drawn
        EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))  # the first button we will click
    )  

    driver.find_element(By.ID, "add-to-cart-sauce-labs-backpack").click()  
    driver.find_element(By.ID, "add-to-cart-sauce-labs-bike-light").click()  
    driver.find_element(By.ID, "add-to-cart-sauce-labs-bolt-t-shirt").click()  
    driver.find_element(By.ID, "add-to-cart-sauce-labs-fleece-jacket").click()  
    driver.find_element(By.ID, "add-to-cart-sauce-labs-onesie").click()  
    driver.find_element(By.CSS_SELECTOR, '[data-test="add-to-cart-test.allthethings()-t-shirt-(red)"]').click()  

    badge = driver.find_element(By.CLASS_NAME, "shopping_cart_badge")  # find the red number on the cart icon
    assert badge.text == "6"  
    remove_buttons = driver.find_elements(By.XPATH, "//button[text()='Remove']")  
    assert len(remove_buttons) == 6  


def test_f31_complete_an_order(driver):  
    # --- Login ---
    driver.find_element(By.ID, "user-name").send_keys("standard_user")  
    driver.find_element(By.ID, "password").send_keys("secret_sauce")  
    driver.find_element(By.ID, "login-button").click()  # click Login
    WebDriverWait(driver, 10).until(EC.url_contains("inventory.html"))  

    # --- Add 2 items and open the cart ---
    WebDriverWait(driver, 10).until(  # wait until the Products page is drawn
        EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))  
    )
    driver.find_element(By.ID, "add-to-cart-sauce-labs-backpack").click()  
    driver.find_element(By.ID, "add-to-cart-sauce-labs-bike-light").click()  
    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()  
    WebDriverWait(driver, 10).until(  # wait until the Checkout button can be clicked
        EC.element_to_be_clickable((By.ID, "checkout"))
    ).click() 

    # --- Checkout step 1: your information ---
    driver.find_element(By.ID, "checkout").click()  
    first_name = WebDriverWait(driver, 10).until(  
        EC.visibility_of_element_located((By.ID, "first-name"))  
    )
    first_name.send_keys("Dexter")  
    driver.find_element(By.ID, "last-name").send_keys("Morgan")  
    driver.find_element(By.ID, "postal-code").send_keys("66100")  
    driver.find_element(By.ID, "continue").click()  

    # --- Checkout step 2: overview ---
    subtotal = WebDriverWait(driver, 10).until(  
        EC.visibility_of_element_located((By.CSS_SELECTOR, '[data-test="subtotal-label"]'))
    ) 
    subtotal = driver.find_element(By.CSS_SELECTOR, '[data-test="subtotal-label"]')  
    assert subtotal.text == "Item total: $39.98"  
    driver.find_element(By.ID, "finish").click()  

    # --- Order complete ---
    header = WebDriverWait(driver, 10).until(  
        EC.visibility_of_element_located((By.CLASS_NAME, "complete-header")) 
    )
    assert header.text == "Thank you for your order!"  
    assert "checkout-complete.html" in driver.current_url  
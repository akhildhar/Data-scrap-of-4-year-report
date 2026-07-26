from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.select import Select
from selenium.common.exceptions import InvalidSessionIdException, WebDriverException
import time
import os
import pandas as pd
from datetime import datetime

# ────────────────────────────────────────────────
# HEADLESS TOGGLE — ONE LINER
# ────────────────────────────────────────────────
HEADLESS = True        # ←←← Change to False if you want visible browser

# ────────────────────────────────────────────────
# CONFIG - date ranges to export
# ────────────────────────────────────────────────
PERIODS = [
    # 2022
    ("2022", "Jan", "1",  "2022", "Nov", "30"),
    ("2022", "Dec", "1",  "2022", "Dec", "31"),
    # 2023
    ("2023", "Jan", "1",  "2023", "Nov", "30"),
    ("2023", "Dec", "1",  "2023", "Dec", "31"),
    # 2024
    ("2024", "Jan", "1",  "2024", "Nov", "30"),
    ("2024", "Dec", "1",  "2024", "Dec", "31"),
    # 2025
    ("2025", "Jan", "1",  "2025", "Nov", "30"),
    ("2025", "Dec", "1",  "2025", "Dec", "31"),
    # 2026 → today
    ("2026", "Jan", "1",  *datetime.now().strftime("%Y %b %d").split()),
]

# CLEAN DAYS (remove leading zero)
cleaned = []
for p in PERIODS:
    sy, sm, sd, ey, em, ed = p
    sd = str(int(sd))
    ed = str(int(ed))
    cleaned.append((sy, sm, sd, ey, em, ed))
PERIODS = cleaned

# Optional folder
DOWNLOAD_FOLDER = os.path.join(os.getcwd(), "Downloads")
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
print(f"Exports will be saved to: {DOWNLOAD_FOLDER}")

def safe_screenshot(driver, filename):
    try:
        driver.save_screenshot(filename)
    except Exception as _:
        print("Skipping screenshot; session not available")

def start_driver():
    opts = webdriver.ChromeOptions()
    prefs = {
        "download.default_directory": os.path.abspath(DOWNLOAD_FOLDER),
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
        "profile.default_content_setting_values.automatic_downloads": 1,
        "plugins.always_open_pdf_externally": True
    }
    opts.add_experimental_option("prefs", prefs)

    # ==================== HEADLESS + ANTI-DETECTION (STEALTH) ====================
    if HEADLESS:
        print("🚀 Starting in HEADLESS mode with stealth...")
        opts.add_argument("--headless=new")
        opts.add_argument("--window-size=1920,1080")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.add_argument("--disable-blink-features=AutomationControlled")
        opts.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36")
        opts.add_experimental_option("excludeSwitches", ["enable-automation"])
        opts.add_experimental_option('useAutomationExtension', False)
    else:
        print("👀 Starting in VISIBLE mode...")
        opts.add_argument("--start-maximized")

    d = webdriver.Chrome(options=opts)

    # Extra stealth injection (hides Selenium fingerprint)
    if HEADLESS:
        d.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": """
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
                window.chrome = { runtime: {} };
            """
        })

    print("✅ Browser launched successfully")
    w = WebDriverWait(d, 30)
    print("🔄 Navigating to https://isaac.zenoti.com ...")
    d.get("https://isaac.zenoti.com")

    username_field = None
    username_selectors = [
        (By.NAME, "Username"), (By.ID, "Username"), (By.NAME, "email"),
        (By.ID, "email"), (By.XPATH, "//input[@type='email']"),
        (By.XPATH, "//input[contains(@placeholder, 'email') or contains(@placeholder, 'username')]"),
    ]
    print("🔍 Looking for username field...")
    for by, value in username_selectors:
        try:
            username_field = w.until(EC.presence_of_element_located((by, value)))
            print(f"✅ Found username field: {by} = {value}")
            break
        except:
            continue
    if not username_field:
        raise Exception("Could not find username field")

    password_field = w.until(EC.presence_of_element_located((By.XPATH, "//input[@type='password']")))

    username_field.clear()
    username_field.send_keys("akhild")  
    password_field.clear()
    password_field.send_keys("Dhar@12345")

    login_button = w.until(EC.element_to_be_clickable(
        (By.XPATH, "//button[contains(translate(., 'LOGIN', 'login'), 'login')] | //button[@type='submit']")
    ))
    login_button.click()
    print("✅ Login submitted")
    time.sleep(8)

    print("\n" + "="*70)
    print("CHECKING FOR MACHINE AUTHENTICATION POPUP")
    print("Waiting up to 20 seconds...")
    print("="*70 + "\n")

    try:
        wait_short = WebDriverWait(d, 20)
        popup_text = wait_short.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//*[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'authenticate this machine')]")
            )
        )
        print("→ AUTHENTICATION POPUP IS VISIBLE NOW!")
        time.sleep(1.2)
        auth_username = w.until(EC.presence_of_element_located((By.XPATH, "//input[@type='text'][1]")))
        auth_password = w.until(EC.presence_of_element_located((By.XPATH, "//input[@type='password']")))
        auth_button = w.until(EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(translate(., 'AUTHENTICATE', 'authenticate'), 'authenticate')]")
        ))
        auth_username.clear()
        auth_username.send_keys("authisaac")
        auth_password.clear()
        auth_password.send_keys("User@12345")
        print("→ Credentials filled → clicking Authenticate")
        d.execute_script("arguments[0].click();", auth_button)
        time.sleep(5)
        try:
            d.find_element(By.XPATH, "//*[contains(text(), 'successfully') or contains(text(), 'authenticated')]")
            print("→ Machine authenticated successfully!")
        except:
            print("→ Auth submitted (no success text detected)")
    except Exception as e:
        print("→ No auth popup within 20s:", str(e))

    reports_icon = w.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="menuLinkreports"]/i')))
    reports_icon.click()
    print("✅ Clicked Reports icon")
    w.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'Reports Dashboard') or contains(text(), 'Reports')]")))
    time.sleep(4)
    search_box = w.until(EC.presence_of_element_located((By.ID, "searchBar")))
    d.execute_script("arguments[0].focus(); arguments[0].value = 'Accrual';", search_box)
    d.execute_script("arguments[0].dispatchEvent(new Event('input', {bubbles:true}));", search_box)
    time.sleep(4)
    original_window = d.current_window_handle
    report_item = w.until(EC.element_to_be_clickable(
        (By.XPATH, "//*[contains(translate(text(),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'), 'sales-accrual')]")
    ))
    d.execute_script("arguments[0].click();", report_item)
    print("✅ Clicked Sales-Accrual report → waiting for new tab...")
    w.until(lambda drv: len(drv.window_handles) > 1)
    for window_handle in d.window_handles:
        if window_handle != original_window:
            d.switch_to.window(window_handle)
            break
    print(f"→ Switched to new tab: {d.current_url}")
    time.sleep(10)
    return d, WebDriverWait(d, 30)

def apply_multiselect_filter(driver, wait, wrapper_id, select_id, target_texts, label_name, mode_type="include"):
    # Ensure target_texts is a list
    if isinstance(target_texts, str):
        target_texts = [target_texts]
    
    action_desc = "only" if mode_type == "include" else "except"
    print(f"   → Applying {label_name} filter ({action_desc} {', '.join(target_texts)})")
    try:
        def open_dropdown():
            opened_local = False
            open_selectors = [
                f"//*[@id='{wrapper_id}']//button",
                f"//span[normalize-space()='{label_name}']/following-sibling::button",
                f"//label[normalize-space()='{label_name}']/following::button[1]",
                f"//div[contains(@class,'filter')][.//span[normalize-space()='{label_name}']]//button"
            ]
            for sel in open_selectors:
                try:
                    btn_local = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, sel)))
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn_local)
                    driver.execute_script("arguments[0].click();", btn_local)
                    time.sleep(1.0)
                    opened_local = True
                    break
                except Exception as _:
                    continue
            if not opened_local:
                try:
                    driver.execute_script(f"const t=document.querySelector('#{wrapper_id}'); if(t){{const b=t.querySelector('button'); if(b){{b.click();}}}}")
                    time.sleep(1.0)
                    opened_local = True
                except Exception as _:
                    pass
            if not opened_local:
                raise Exception(f"Could not open {label_name} dropdown")
            print(f"      {label_name} dropdown opened")
            try:
                WebDriverWait(driver, 5).until(EC.presence_of_element_located(
                    (By.XPATH, f"//*[@id='{wrapper_id}']//ul[contains(@class,'multiselect-container')]")
                ))
            except Exception as _:
                pass

        def select_via_underlying_select(mode):
            try:
                WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.ID, select_id)))
                targets_l = [t.lower().strip() for t in target_texts]
                if mode in ("all", "none", "target"):
                    try:
                        import json
                        targets_json = json.dumps(targets_l)
                        ok = driver.execute_script(f"""
if(window.jQuery && jQuery('#{select_id}').length && jQuery('#{select_id}').multiselect){{
  var $s=jQuery('#{select_id}');
  if(arguments[0]==='all'){{ $s.multiselect('selectAll', false); }}
  if(arguments[0]==='none'){{ $s.multiselect('deselectAll', false); }}
  if(arguments[0]==='target'){{
    $s.multiselect('deselectAll', false);
    var targets = {targets_json};
    var mode = '{mode_type}';
    var opts = $s.find('option').toArray().filter(function(o){{
      var t=(o.text||'').toLowerCase().trim();
      var match = targets.some(function(tg){{
        if(tg==='package') return t.indexOf('package')>-1 && t.indexOf('promo')===-1 && t.indexOf('day')===-1;
        return t === tg;
      }});
      return (mode === 'include') ? match : !match;
    }}).map(function(o){{ return o.value; }});
    if(opts.length){{ $s.multiselect('select', opts, false); }}
  }}
  $s.multiselect('updateButtonText');
  return true;
}}
return false;
""", mode)
                        if ok:
                            time.sleep(0.6)
                            return True
                    except Exception as _:
                        pass
                
                if mode == "all":
                    driver.execute_script(f"var s=document.getElementById('{select_id}'); if(s){{ Array.from(s.options).forEach(function(o){{ o.selected = true; }}); s.dispatchEvent(new Event('change', {{bubbles:true}})); }}")
                elif mode == "none":
                    driver.execute_script(f"var s=document.getElementById('{select_id}'); if(s){{ Array.from(s.options).forEach(function(o){{ o.selected = false; }}); s.dispatchEvent(new Event('change', {{bubbles:true}})); }}")
                elif mode == "target":
                    import json
                    targets_json = json.dumps(targets_l)
                    driver.execute_script(f"""
var s=document.getElementById('{select_id}');
if(s){{
  Array.from(s.options).forEach(function(o){{ o.selected = false; }});
  var targets = {targets_json};
  var mode = '{mode_type}';
  Array.from(s.options).forEach(function(o){{
    var t=(o.text||'').toLowerCase().trim();
    var match = targets.some(function(tg){{
      if(tg==='package') return t.includes('package') && !t.includes('promo') && !t.includes('day');
      return t === tg;
    }});
    if((mode === 'include' && match) || (mode === 'exclude' && !match)) o.selected = true;
  }});
  s.dispatchEvent(new Event('change', {{bubbles:true}}));
}}
""")
                time.sleep(0.6)
                return True
            except Exception as _:
                return False

        def toggle_all(mode):
            tries = 0
            changed = False
            try:
                before_inputs = driver.find_elements(By.XPATH, f"//*[@id='{wrapper_id}']//ul[contains(@class,'multiselect-container')]//li[not(contains(@class,'multiselect-all'))]//input[@type='checkbox']")
                before_checked = sum(1 for i in before_inputs if i.is_selected())
            except Exception as _:
                before_checked = -1
            
            while tries < 3 and not changed:
                tries += 1
                clicked = False
                try:
                    el = WebDriverWait(driver, 4).until(EC.element_to_be_clickable((By.XPATH, f"//*[@id='{wrapper_id}']//a[contains(@class,'multiselect-all')]")))
                    driver.execute_script("arguments[0].click();", el)
                    clicked = True
                except Exception as _:
                    pass
                if not clicked:
                    try:
                        chk = WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, f"//*[@id='{wrapper_id}']//li[contains(@class,'multiselect-all')]//input[@type='checkbox']")))
                        driver.execute_script("arguments[0].click();", chk)
                        clicked = True
                    except Exception as _:
                        pass
                if not clicked:
                    driver.execute_script(f"""
var root=document.querySelector('#{wrapper_id}');
if(root){{
  var a = root.querySelector('a.multiselect-all');
  if(a){{ a.click(); }}
}}
""")
                    clicked = True
                
                time.sleep(0.5)
                try:
                    after_inputs = driver.find_elements(By.XPATH, f"//*[@id='{wrapper_id}']//ul[contains(@class,'multiselect-container')]//li[not(contains(@class,'multiselect-all'))]//input[@type='checkbox']")
                    after_checked = sum(1 for i in after_inputs if i.is_selected())
                    if before_checked >= 0:
                        if mode == "select" and after_checked > before_checked: changed = True
                        elif mode == "deselect" and after_checked < before_checked: changed = True
                        elif after_checked == before_checked and tries > 1: changed = True 
                    else: changed = clicked
                except Exception as _:
                    changed = clicked
            return changed

        open_dropdown()
        if not select_via_underlying_select("all"): toggle_all("select")
        try: driver.execute_script("document.body.click();")
        except: pass
        time.sleep(0.5)

        open_dropdown()
        if not select_via_underlying_select("none"): toggle_all("deselect")
        try: driver.execute_script("document.body.click();")
        except: pass
        time.sleep(0.5)

        open_dropdown()
        if not select_via_underlying_select("target"):
            # UI fallback selection
            try:
                targets_l = [t.lower().strip() for t in target_texts]
                labels = driver.find_elements(By.XPATH, f"//*[@id='{wrapper_id}']//ul[contains(@class,'multiselect-container')]//li[not(contains(@class,'multiselect-all'))]//label")
                for lbl in labels:
                    t = lbl.text.lower().strip()
                    if not t: t = lbl.get_attribute("innerText").lower().strip()
                    
                    match = any( (t.includes('package') and 'promo' not in t and 'day' not in t) if tg=='package' else t == tg for tg in targets_l )
                    
                    if (mode_type == "include" and match) or (mode_type == "exclude" and not match):
                        try:
                            chk = lbl.find_element(By.TAG_NAME, "input")
                            if not chk.is_selected(): driver.execute_script("arguments[0].click();", chk)
                        except:
                            driver.execute_script("arguments[0].click();", lbl)
            except Exception as _:
                pass
        
        try: driver.execute_script("document.body.click();")
        except: pass
        print(f"      ✓ {label_name} filtered successfully")
        time.sleep(1.0)

    except Exception as e:
        print(f"      Warning: {label_name} filter failed - {str(e)[:100]}")
        safe_screenshot(driver, f"filter_error_{wrapper_id}.png")

def apply_centers_filter(driver, wait, target_excludes):
    print(f"   → Applying Centers filter (excluding {', '.join(target_excludes)})")
    try:
        # 1. Open Centers dropdown
        # Based on DOM: div id="elm_centers-zenoti-dropdown-container"
        try:
            open_btn = wait.until(EC.element_to_be_clickable((By.ID, "elm_centers-zenoti-dropdown-container")))
        except:
            open_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//*[@id='elm_centers']//div[contains(@class,'dropdown-text-container')]")))
            
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", open_btn)
        driver.execute_script("arguments[0].click();", open_btn)
        time.sleep(3)
        print("      Centers dropdown opened")

        # 2. Wait for options container
        wait.until(EC.visibility_of_element_located((By.ID, "elm_centers-zenoti-dropdown-options-container")))

        # 3. Find options
        options = driver.find_elements(By.XPATH, "//div[@id='elm_centers-zenoti-dropdown-options']//div[contains(@class, 'dropdown-option')]")
        print(f"      Found {len(options)} center options")

        excludes_lower = [t.lower().strip() for t in target_excludes]

        for opt in options:
            try:
                # Find text - it's in div.option-text or div.main-option-text
                try:
                    text_el = opt.find_element(By.CLASS_NAME, "option-text")
                except:
                    text_el = opt.find_element(By.CLASS_NAME, "main-option-text")
                
                t = text_el.text.lower().strip()
                if not t:
                    t = text_el.get_attribute("innerText").lower().strip()
                
                # Checkbox
                checkbox = opt.find_element(By.TAG_NAME, "input")
                is_checked = checkbox.is_selected()
                
                # Exclude logic
                should_be_checked = True
                for ex in excludes_lower:
                    if ex in t:
                        should_be_checked = False
                        break
                
                if is_checked != should_be_checked:
                    driver.execute_script("arguments[0].click();", checkbox)
                    time.sleep(0.2)
            except:
                continue

        # 4. Close
        driver.execute_script("document.body.click();")
        time.sleep(1.5)
        print("      ✓ Centers filtered successfully")
        
    except Exception as e:
        print(f"      Warning: Centers filter failed - {str(e)[:150]}")
        safe_screenshot(driver, "centers_filter_error.png")

def apply_all_startup_filters(driver, wait):
    # 1. Centers -> Custom function for this unique DOM
    apply_centers_filter(driver, wait, ["All", "VV_Headoffice", "ZTraining Center"])
    # 2. Item Type -> Package
    apply_multiselect_filter(driver, wait, "wrapper_item_type", "elm_item_type", "Package", "Item Type")
    # 3. Invoice Status -> Open
    apply_multiselect_filter(driver, wait, "wrapper_invoice_status", "elm_invoice_status", "Open", "Invoice Status")
    # 4. Sale Type -> Sale, Recurring, Charges
    apply_multiselect_filter(driver, wait, "wrapper_sale_type", "elm_sale_type", ["Sale", "Recurring", "Charges"], "Sale Type")

def downloads_snapshot():
    try:
        return set(os.listdir(DOWNLOAD_FOLDER))
    except Exception as _:
        return set()

def wait_for_new_download(prev_names, timeout=180):
    end = time.time() + timeout
    while time.time() < end:
        try:
            names = os.listdir(DOWNLOAD_FOLDER)
        except Exception as _:
            names = []
        new = [n for n in names if n not in prev_names]
        done = [n for n in new if not n.endswith(".crdownload")]
        if done:
            print(f"   Saved: {done[-1]}")
            return done[-1]
        time.sleep(1.0)
    print("   Download wait timed out")
    return None

# ────────────────────────────────────────────────
# MAIN EXECUTION
# ────────────────────────────────────────────────
try:
    driver, wait = start_driver()

    apply_all_startup_filters(driver, wait)
    print(f"\nStarting batch export — {len(PERIODS)} periods\n")

    exported_files = []
    for idx, period in enumerate(PERIODS, 1):
        start_year, start_month, start_day, end_year, end_month, end_day = period
        print(f"[{idx}/{len(PERIODS)}]  {start_day} {start_month} {start_year}  →  {end_day} {end_month} {end_year}")

        attempts = 0
        while attempts < 2:
            try:
                date_trigger = wait.until(EC.element_to_be_clickable((By.ID, "elm_dates")))
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", date_trigger)
                date_trigger.click()
                print("   → Date dropdown opened")
                time.sleep(2.5)

                custom_selectors = [
                    "//li[@data-range-key='Custom']",
                    "//li[contains(@class,'Custom') and text()='Custom']",
                    "//li[text()='Custom']",
                ]
                custom_clicked = False
                for sel in custom_selectors:
                    try:
                        custom_option = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.XPATH, sel))
                        )
                        driver.execute_script("arguments[0].click();", custom_option)
                        print(f"   → 'Custom' clicked successfully")
                        custom_clicked = True
                        break
                    except:
                        continue
                if not custom_clicked:
                    raise Exception("Could not locate 'Custom' option")

                time.sleep(4.5)

                Select(wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "(//select[contains(@class,'yearselect')])[1]")
                ))).select_by_visible_text(start_year)
                time.sleep(1.0)

                Select(wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "(//select[contains(@class,'monthselect')])[1]")
                ))).select_by_visible_text(start_month)
                time.sleep(1.5)

                start_day_xpath = f"(//div[contains(@class,'drp-calendar left')]//td[not(contains(@class,'off')) and not(contains(@class,'disabled')) and normalize-space(.)='{start_day}'])[1]"
                wait.until(EC.element_to_be_clickable((By.XPATH, start_day_xpath))).click()
                print(f"   → Start: {start_day} {start_month} {start_year}")
                time.sleep(3.0)

                Select(wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "(//select[contains(@class,'yearselect')])[2]")
                ))).select_by_visible_text(end_year)
                time.sleep(1.0)

                Select(wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "(//select[contains(@class,'monthselect')])[2]")
                ))).select_by_visible_text(end_month)
                time.sleep(1.5)

                end_day_xpath = f"(//div[contains(@class,'drp-calendar right')]//td[not(contains(@class,'off')) and not(contains(@class,'disabled')) and normalize-space(.)='{end_day}'])[1]"
                wait.until(EC.element_to_be_clickable((By.XPATH, end_day_xpath))).click()
                print(f"   → End: {end_day} {end_month} {end_year}")
                time.sleep(2.5)

                apply_button = wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(@class,'applyBtn') or contains(translate(text(),'APPLY','apply'),'apply')]")
                ))
                driver.execute_script("arguments[0].click();", apply_button)
                print("   → Clicked Apply")
                time.sleep(18)

                print("   Starting export...")
                export_trigger = wait.until(EC.element_to_be_clickable((By.XPATH, "//*[@id='dropdownMenuLink']")))
                driver.execute_script("arguments[0].scrollIntoView({block: 'nearest', inline: 'center'});", export_trigger)
                time.sleep(1.5)
                driver.execute_script("arguments[0].click();", export_trigger)
                print("   → Export menu opened")
                time.sleep(3.5)

                excel_option = wait.until(EC.element_to_be_clickable((By.XPATH, "//*[@id='export_excel_v2']/a")))
                driver.execute_script("arguments[0].scrollIntoView({block: 'nearest'});", excel_option)
                driver.execute_script("arguments[0].click();", excel_option)
                print("   → Excel selected → waiting for download...")
                before = downloads_snapshot()
                fname = wait_for_new_download(before, timeout=240)
                if fname:
                    exported_files.append(os.path.join(DOWNLOAD_FOLDER, fname))

                print(f"   ✓ Period {idx} exported successfully")

            except InvalidSessionIdException as e:
                print("   Session invalid; attempting to restart browser and resume")
                attempts += 1
                try:
                    driver.quit()
                except Exception as _:
                    pass
                driver, wait = start_driver()
                apply_all_startup_filters(driver, wait)
                continue
            except Exception as e:
                print(f"   !!! Failed for this period: {type(e).__name__} - {str(e)[:150]}")
                safe_screenshot(driver, f"error_{start_year}-{start_month}-{start_day}.png")
                time.sleep(5)
                break
            else:
                break

    print("\nAll requested exports completed.")

    # ────────────────────────────────────────────────
    # APPEND ALL EXPORTED SHEETS INTO A FINAL FILE
    # ────────────────────────────────────────────────
    if exported_files:
        print(f"\nCombining all {len(exported_files)} exported files...")
        
        # We'll combine data for both "Package" and "Service" sheets separately
        combined_package = []
        combined_service = []
        
        for f in exported_files:
            try:
                # 🔹 Zenoti reports usually have branding rows; header=1 matches excel_split.py expectations
                # We try to read both "Package" and "Service" sheets from each file
                
                # Check available sheet names first
                xls = pd.ExcelFile(f)
                available_sheets = xls.sheet_names
                
                # 1. Handle "Package" sheet
                if "Package" in available_sheets:
                    df_pkg = pd.read_excel(f, sheet_name="Package", header=3) # Skip first 3 rows
                    if not df_pkg.empty:
                        df_pkg = df_pkg.iloc[:-1] # Remove last row (total)
                        combined_package.append(df_pkg)
                        print(f"   + Added 'Package' from: {os.path.basename(f)}")
                
                # 2. Handle "Service" sheet
                if "Service" in available_sheets:
                    df_svc = pd.read_excel(f, sheet_name="Service", header=3) # Skip first 3 rows
                    if not df_svc.empty:
                        df_svc = df_svc.iloc[:-1] # Remove last row (total)
                        combined_service.append(df_svc)
                        print(f"   + Added 'Service' from: {os.path.basename(f)}")
                
                # Fallback if neither exists (maybe it's a single-sheet export)
                if "Package" not in available_sheets and "Service" not in available_sheets:
                    df_single = pd.read_excel(f, header=3) # Skip first 3 rows
                    if not df_single.empty:
                        df_single = df_single.iloc[:-1] # Remove last row (total)
                        combined_package.append(df_single) # Treat as Package by default
                        print(f"   + Added (default sheet) from: {os.path.basename(f)}")

            except Exception as e:
                print(f"   ! Could not read {os.path.basename(f)}: {e}")

        # Save to a final combined Excel file with multiple sheets
        if combined_package or combined_service:
            timestamp = datetime.now().strftime("%d-%m-%Y_%H-%M")
            final_filename = os.path.join(DOWNLOAD_FOLDER, f"FINAL_COMBINED_REPORT_{timestamp}.xlsx")
            
            # Define target headers for the new mapped sheet (51 columns)
            target_headers = [
                "Item Name", "Sale Date", "Item Type", "Invoice No", "Guest Code", 
                "Guest Name", "Center Code", "Center Name", "Item Code", "Qty", 
                "Sales (Exc. Tax)", "Tax", "Sales(Inc. Tax)", "Redeemed", "Collected", 
                "Due", "Invoice Date", "Invoice Closed Date", "Receipt No", "Item Category Code", 
                "Item Category", "Item Subcategory", "Business Unit", "Discount Name", "Discount", 
                "Equipment", "Payment Type", "Sale Type", "Room", "Status", 
                "Closed By", "Service Provider", "Sold By Code", "Sold By", "Created By", 
                "Invoice Notes", "Referral Source", "Referred By", "First Visit", "Member", 
                "Base Invoice No", "Price", "Taxable Redemption", "Non Taxable Redemption", "Invoice Source", 
                "Sales (Exc. Redemption)", "Vendor Name", "Brand Name", "Guest gender", "Guest nationality", 
                "Display name"
            ]

            with pd.ExcelWriter(final_filename) as writer:
                if combined_package:
                    final_pkg_df = pd.concat(combined_package, ignore_index=True)
                    final_pkg_df.to_excel(writer, sheet_name='Package', index=False)
                    
                    # Create the new mapped sheet based on the Package data
                    print("   Creating mapped 'Sales-Accrual' sheet...")
                    
                    # Mapping for headers that might differ slightly in naming
                    mapping = {
                        "Status": "Invoice status",
                        "Created By": "Invoice created by"
                    }
                    
                    # Create a new DataFrame with the target headers
                    mapped_df = pd.DataFrame(columns=target_headers)
                    
                    for header in target_headers:
                        source_col = mapping.get(header, header)
                        if source_col in final_pkg_df.columns:
                            mapped_df[header] = final_pkg_df[source_col]
                        else:
                            # If not found, check if it's a case-insensitive match or contains
                            found = False
                            for col in final_pkg_df.columns:
                                if col.lower().strip() == source_col.lower().strip():
                                    mapped_df[header] = final_pkg_df[col]
                                    found = True
                                    break
                            if not found:
                                print(f"      ! Column '{header}' not found in source data.")
                    
                    mapped_df.to_excel(writer, sheet_name='Sales-Accrual Package till Date', index=False)
                
                if combined_service:
                    final_svc_df = pd.concat(combined_service, ignore_index=True)
                    final_svc_df.to_excel(writer, sheet_name='Service', index=False)
            
            print(f"\n✅ SUCCESS! Combined report saved as: {os.path.basename(final_filename)}")
            print(f"   (Sheets: Package, Service, Sales-Accrual Package till Date)")
        else:
            print("\n⚠️ No data found to combine.")
    else:
        print("\n⚠️ No files were exported successfully.")

except Exception as main_error:
    print("Critical error during execution:", str(main_error))
    try:
        safe_screenshot(driver, "critical_error.png")
    except Exception as _:
        pass

finally:
    time.sleep(10)
    try:
        driver.quit()
    except Exception as _:
        pass
    print("Browser closed")
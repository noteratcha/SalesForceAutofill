from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
import re
import pyautogui
import pyperclip
from tkinter import messagebox
import ctypes

pyautogui.FAILSAFE = False

def focus_chrome():
    try:
        EnumWindows = ctypes.windll.user32.EnumWindows
        EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
        GetWindowText = ctypes.windll.user32.GetWindowTextW
        GetWindowTextLength = ctypes.windll.user32.GetWindowTextLengthW
        IsWindowVisible = ctypes.windll.user32.IsWindowVisible

        def foreach_window(hwnd, lParam):
            if IsWindowVisible(hwnd):
                length = GetWindowTextLength(hwnd)
                buff = ctypes.create_unicode_buffer(length + 1)
                GetWindowText(hwnd, buff, length + 1)
                if "Google Sheets" in buff.value or "Google Chrome" in buff.value or "Salesforce" in buff.value:
                    ctypes.windll.user32.SetForegroundWindow(hwnd)
                    return False
            return True

        EnumWindows(EnumWindowsProc(foreach_window), 0)
        time.sleep(0.5)
    except:
        pass

def login_salesforce(app_instance):
    print("\n=======================================================")
    print(">>> 🔄 ขั้นตอนที่ 1: เชื่อมต่อและล็อกอินเข้าสู่ Salesforce <<<")
    print("=======================================================")
    print("กำลังเตรียม Chrome Browser...")
    
    # 1. พยายามเชื่อมต่อกับ Chrome ที่เปิดอยู่แล้ว (ถ้ามี) 
    try:
        options = webdriver.ChromeOptions()
        options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
        driver = webdriver.Chrome(options=options)
        print("✅ เชื่อมต่อกับ Chrome ที่เปิดอยู่แล้วสำเร็จ!")
    except:
        print("กำลังเปิด Chrome Browser หน้าต่างใหม่...")
        new_options = webdriver.ChromeOptions()
        # อนุญาต Notification อัตโนมัติ (1 = Allow, 2 = Block) เพื่อไม่ให้มี Popup มากวนใจ
        new_options.add_experimental_option("prefs", {
            "profile.default_content_setting_values.notifications": 1
        })
        driver = webdriver.Chrome(options=new_options)
        driver.maximize_window()

    # 2. ตรวจสอบว่ามี Tab ไหนที่เปิด Salesforce หรือ Google Sheets อยู่แล้วบ้าง
    sf_handle = None
    gs_handle = None
    
    for handle in driver.window_handles:
        driver.switch_to.window(handle)
        current_url = driver.current_url.lower()
        if "salesforce.com" in current_url or "force.com" in current_url:
            sf_handle = handle
        elif "docs.google.com/spreadsheets" in current_url:
            gs_handle = handle

    # 3. จัดการหน้า Salesforce (ล็อกอิน หรือ ข้าม)
    if sf_handle:
        print("✅ พบหน้า Salesforce ที่เปิดอยู่แล้ว! (ข้ามขั้นตอนการเข้าสู่ระบบ)")
        driver.switch_to.window(sf_handle)
    else:
        login_url = "https://praisanee.my.salesforce.com/"
        print(f"กำลังไปที่เว็บไซต์: {login_url}")
        driver.get(login_url)
        
        try:
            print("กำลังกรอก Username และ Password อัตโนมัติ...")
            # รอช่อง username ปรากฏ
            user_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            pass_input = driver.find_element(By.ID, "password")
            login_btn = driver.find_element(By.ID, "Login")
            
            user_input.clear()
            user_input.send_keys("patcharaporn.po@thailandpost.com")
            
            pass_input.clear()
            pass_input.send_keys("Region@101010")
            time.sleep(0.5)
            login_btn.click()
            print("กดปุ่มเข้าสู่ระบบอัตโนมัติแล้ว! (หากมีการขอ OTP กรุณากรอกด้วยตัวเอง)")
            
            # ปิด Popup รหัสผ่านรั่วไหลของ Google Chrome (ถ้ามี)
            time.sleep(2) # รอให้ Popup เด้งขึ้นมา
            focus_chrome() # ดึงหน้าต่าง Chrome มาไว้ข้างหน้า
            pyautogui.press('enter') # กดปุ่ม OK บน Popup อัตโนมัติ
        except Exception as e:
            print("ไม่สามารถกรอกรหัสผ่านอัตโนมัติได้ กรุณากรอกด้วยตัวเอง...")
        
        print("\nโปรแกรมกำลังรอจนกว่าคุณจะเข้าสู่ระบบสำเร็จ (รอได้สูงสุด 10 นาที)...\n")

        wait_time = 0
        logged_in = False
        global user_submitted_otp
        
        while wait_time < 600:
            try:
                current_url = driver.current_url.lower()
                if "lightning" in current_url or "home" in current_url or "setup" in current_url:
                    logged_in = True
                    break
                    
                if user_submitted_otp:
                    otp_to_fill = user_submitted_otp
                    user_submitted_otp = "" # Reset
                    
                    try:
                        # หาช่องกรอก OTP (id='emc' สำหรับ email, 'smc' สำหรับ sms)
                        try:
                            otp_input = driver.find_element(By.ID, "emc")
                        except:
                            try:
                                otp_input = driver.find_element(By.ID, "smc")
                            except:
                                otp_input = driver.switch_to.active_element
                                
                        otp_input.clear()
                        otp_input.send_keys(otp_to_fill)
                        print(f"✅ บอทกรอกรหัส OTP {otp_to_fill} ลงบนหน้าเว็บแล้ว!")
                        time.sleep(0.5)
                        
                        # ลองหาปุ่มยืนยัน
                        try:
                            verify_btn = driver.find_element(By.ID, "save")
                            verify_btn.click()
                            print("✅ บอทกดปุ่มยืนยัน (Verify) ให้แล้ว!")
                        except:
                            print("⚠️ ไม่พบปุ่มยืนยัน กรุณากดปุ่มบนเบราว์เซอร์ด้วยตัวเอง")
                    except Exception as e:
                        print(f"❌ ไม่สามารถกรอก OTP อัตโนมัติได้: {e}")
                        
            except Exception as e:
                pass # ignore if driver is not ready or window closed
                
            time.sleep(1)
            wait_time += 1
            
        if logged_in:
            print("[SUCCESS] เข้าสู่ระบบ / ยืนยันตัวตนสำเร็จแล้ว!")
        else:
            print(f"❌ หมดเวลาการรอเข้าสู่ระบบ หรือเกิดข้อผิดพลาด")
            return

    # 4. จัดการหน้า Google Sheets (เปิดใหม่ หรือ ข้าม)
    # อ่านค่าบรรทัดเริ่มต้นจากหน้าจอ GUI
    try:
        row = int(app_instance.row_entry.get().strip())
    except:
        row = 2
        app_instance.row_entry.delete(0, 'end')
        app_instance.row_entry.insert(0, '2')
        
    gsheet_url = f"https://docs.google.com/spreadsheets/d/1-avo189b2ReVHbRRs3kUVK9ylCp8t8h9d-Z9zv8UaKk/edit?gid=439916865&range=A{row}"
    
    if gs_handle:
        print(f"✅ พบหน้า Google Sheets ที่เปิดอยู่แล้ว! (กำลังไปยังบรรทัดที่ {row})")
        driver.switch_to.window(gs_handle)
        driver.get(gsheet_url) # บังคับให้กระโดดไปที่บรรทัดที่กำหนดใน GUI
    else:
        print("\nกำลังเปิดหน้าเว็บ Google Sheets...")
        driver.execute_script("window.open('');")
        driver.switch_to.window(driver.window_handles[-1]) 
        driver.get(gsheet_url)
        print("เปิดหน้าชีต 'รายชื่อลูกค้า(กรองแล้ว)' เรียบร้อยแล้ว")
        
    # ดึงหน้าต่าง Chrome ให้มาอยู่ข้างหน้าสุด (Foreground) เสมอ!
    try:
        driver.minimize_window()
        driver.maximize_window()
        time.sleep(1)
        
        # ใช้ helper function เพื่อดึง Focus หน้าต่างเบราว์เซอร์อย่างปลอดภัยที่สุด
        focus_chrome()
    except:
        pass
        
    print(f"กำลังดึงข้อมูลไปที่บรรทัด {row}...")
    print("รอโหลดหน้าเว็บและข้อมูลให้ครบถ้วน (20 วินาที)...")
    time.sleep(20)
    print("\n*** เริ่มต้นการทำงาน (โปรดอย่าขยับเมาส์หรือคีย์บอร์ด) ***")
    
    def copy_cell():
        pyperclip.copy('')
        # ใช้ ctypes ส่ง Virtual Key Code ของ Ctrl+C เพื่อหลีกเลี่ยงปัญหาคีย์บอร์ดภาษาไทย และไม่มีปุ่ม Insert บนโน้ตบุ๊ก
        try:
            ctypes.windll.user32.keybd_event(0x11, 0, 0, 0) # Ctrl Down
            time.sleep(0.05)
            ctypes.windll.user32.keybd_event(0x43, 0, 0, 0) # C Down
            time.sleep(0.05)
            ctypes.windll.user32.keybd_event(0x43, 0, 2, 0) # C Up
            time.sleep(0.05)
            ctypes.windll.user32.keybd_event(0x11, 0, 2, 0) # Ctrl Up
        except:
            pyautogui.hotkey('ctrl', 'c')
        time.sleep(0.3) # ให้เวลาคลิปบอร์ดอัปเดตอย่างสมบูรณ์
        return pyperclip.paste().strip()

    print('\n=======================================================')
    print('--- เริ่มกระบวนการทำงานอัตโนมัติ (Automated Loop) ---')
    print("\n=======================================================")
    print(">>> 🔄 ขั้นตอนที่ 2: ดึงข้อมูลลูกค้าจาก Google Sheets <<<")
    print("=======================================================")
    print('=======================================================\n')
    while True:
        # สลับกลับไปที่หน้า Google Sheets ทุกครั้งที่เริ่มลูปใหม่ (ถ้าไม่ได้อยู่ที่นั่น)
        try:
            driver.switch_to.window(driver.window_handles[-1])
            time.sleep(1)
            focus_chrome() # ดึงหน้าต่าง Chrome ให้มาแสดงข้างหน้าสุดระดับ OS ป้องกันปัญหา Focus หลุด
        except:
            pass

        print("กำลังค้นหาบรรทัดที่คอลัมน์ A ยังไม่ 'เรียบร้อย'...")
        while True:
            global stop_requested
            if stop_requested: raise Exception("User stopped the bot from GUI")
            val_A = copy_cell()
            if val_A == "เรียบร้อย":
                if row % 10 == 0:
                    print(f"▶ กำลังเลื่อนข้ามบรรทัดที่ {row} ('เรียบร้อย' แล้ว)...")
                pyautogui.press('down')
                row += 1
                # อัปเดตตัวเลขบรรทัดบน GUI
                app_instance.row_entry.delete(0, 'end')
                app_instance.row_entry.insert(0, str(row))
                time.sleep(0.1)
            elif val_A == '':
                # ตรวจสอบว่าเป็นคิวว่างจริงๆ หรือแค่ยังไม่ได้ทำ (เช็คคอลัมน์ B ว่ามีข้อมูลหรือไม่)
                pyautogui.press('right', presses=1, interval=0.05)
                val_B = copy_cell()
                pyautogui.press('left', presses=1, interval=0.05) # กลับมาคอลัมน์ A
                
                if val_B == '':
                    print('\n✅ สิ้นสุดคิวข้อมูล (คอลัมน์ B ว่าง)! จบการทำงานทั้งหมดแล้ว!')
                    messagebox.showwarning("แจ้งเตือน", f"ไม่พบข้อมูลในคอลัมน์ B ที่บรรทัด {row}\nถือว่าสิ้นสุดคิวข้อมูล หรือหน้าต่างเบราว์เซอร์หลุดโฟกัส!")
                    break # หลุดออกจากลูปค้นหาบรรทัด
                else:
                    print(f"พบบรรทัดเป้าหมายแล้วที่บรรทัด: {row} (คอลัมน์ A ว่าง แต่คอลัมน์ B มีข้อมูล)")
                    break
            else:
                print(f"พบบรรทัดเป้าหมายแล้วที่บรรทัด: {row} (ค่าปัจจุบัน: '{val_A}')")
                break
                
        if val_A == '' and val_B == '':
            break # หลุดออกจากลูประบบอัตโนมัติ (หยุดทำงาน)

        print("กำลังเก็บข้อมูลเข้าตัวแปร...")
        Roll = row
        
        pyautogui.press('right', presses=3, interval=0.1) # ไปคอลัมน์ D
        DZipcode = copy_cell()
        
        pyautogui.press('right', presses=2, interval=0.1) # ไปคอลัมน์ F
        FPostofiice = copy_cell()
        
        pyautogui.press('right', presses=2, interval=0.1) # ไปคอลัมน์ H
        HName = copy_cell()
        
        pyautogui.press('right', presses=1, interval=0.1) # ไปคอลัมน์ I
        ILeeder = copy_cell()
        
        pyautogui.press('right', presses=1, interval=0.1) # ไปคอลัมน์ J
        JTel = copy_cell()
        
        pyautogui.press('right', presses=2, interval=0.1) # ไปคอลัมน์ L
        LMember_raw = copy_cell()
        
        # แปลง "A13 (EMS ECOM 5013)" ให้เหลือแค่ "5013" (ดึงตัวเลข 4 หลัก)
        match_lmember = re.search(r'(\d{4})', LMember_raw)
        LMember = match_lmember.group(1) if match_lmember else LMember_raw
        pyautogui.press('right', presses=1, interval=0.1) # ไปคอลัมน์ M
        raw_MPrice = copy_cell()
        MPrice = re.sub(r'\D', '', raw_MPrice)
        
        QStart = "1/4/2026"
        
        pyautogui.press('right', presses=6, interval=0.1) # ไปคอลัมน์ S
        SEnd = copy_cell()
        
        print("\n--- ข้อมูลที่บันทึกได้ ---")
        print(f"Roll: {Roll}")
        print(f"DZipcode: {DZipcode}")
        print(f"FPostofiice: {FPostofiice}")
        print(f"HName: {HName}")
        print(f"ILeeder: {ILeeder}")
        print(f"JTel: {JTel}")
        print(f"LMember: {LMember}")
        print(f"MPrice: {MPrice}")
        print(f"QStart: {QStart}")
        print(f"SEnd: {SEnd}")
        print("--------------------------")
        
        print("กำลังปรับข้อมูลคอลัมน์ A เป็น 'เรียบร้อย'...")
        pyautogui.press('home')
        time.sleep(0.5)
        pyperclip.copy("เรียบร้อย")
        pyautogui.hotkey('shift', 'insert') # ใช้ปุ่มลัดสากล เพื่อป้องกันปัญหาคีย์บอร์ดภาษาไทย
        time.sleep(0.5)
        pyautogui.press('enter')
        print("เสร็จสิ้นการดึงข้อมูลและอัปเดตสถานะ!")
        
        # ---------------------------------------------------------
        # ขั้นตอนที่ 3: สลับกลับไปหน้า Salesforce และค้นหาด้วย HName
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 3: สลับกลับไปหน้า Salesforce และค้นหาด้วย HName <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        print("\nกำลังสลับกลับไปที่หน้า Salesforce...")
        driver.switch_to.window(driver.window_handles[0]) # สลับไป Tab แรก (Salesforce)
        time.sleep(1)
        
        
        try:
            print(f"กำลังเปิดช่องค้นหาหลัก (Global Search) สำหรับ: {HName}")
            
            # วิธีที่ 1: ใช้ Shortcut '/' ของ Salesforce เพื่อโฟกัส Global Search เสมอ
            body = driver.find_element(By.TAG_NAME, 'body')
            body.send_keys(Keys.ESCAPE) # กด Esc เพื่อล้างโฟกัสเดิมก่อน
            time.sleep(0.5)
            body.send_keys('/') # ส่ง '/' เพื่อเปิด Global Search (รองรับภาษาไทย)
            time.sleep(1.5)
            
            search_input = driver.switch_to.active_element
            
            # ถ้าปุ่มลัด / โฟกัสไปที่ปุ่ม (Button) แทนที่จะเป็นช่องพิมพ์ ให้กดปุ่มนั้นก่อนเพื่อเปิดช่องพิมพ์
            if search_input and search_input.tag_name == 'button':
                try:
                    search_input.click()
                except:
                    driver.execute_script("arguments[0].click();", search_input)
                time.sleep(1.5)
                search_input = driver.switch_to.active_element # ดึงโฟกัสใหม่ซึ่งควรจะเป็นช่อง input แล้ว
            
            # ตรวจสอบว่าได้โฟกัสช่องค้นหาจริงๆ หรือไม่ (ถ้าใช่ tag จะเป็น input)
            if search_input and search_input.tag_name == 'input':
                search_input.click()
                search_input.clear()
                
                print("หน่วงเวลา 2 วินาทีเพื่อให้ช่องค้นหาพร้อมรับข้อมูล...")
                time.sleep(2)
                
                # เอาค่าของข้อมูลของตัวแปร HName มาใส่ตรงๆ
                search_input.send_keys(HName)
                
                print(f"[SUCCESS] พิมพ์ชื่อ '{HName}' ลงในช่องค้นหาหลัก (Global Search) แล้ว (กำลังรอ Dropdown...)")
                time.sleep(2.5)
            else:
                # วิธีที่ 2 (สำรอง): ค้นหาปุ่มค้นหาแบบเจาะจงที่อยู่ด้านบนสุด (Header) เท่านั้น!
                # ป้องกันการไปพิมพ์ในช่อง 'ค้นหาโฟลเดอร์' หรือช่องอื่นๆ ที่อยู่ด้านล่าง
                print("Shortcut ไม่ทำงาน กำลังพยายามหาปุ่มค้นหาในแถบ Header...")
                header_search = driver.find_elements(By.XPATH, "//header//button[contains(@aria-label, 'Search') or contains(@aria-label, 'ค้นหา')] | //button[contains(@class, 'global-search')] | //header//input[@type='search']")
                
                # กรองเอาเฉพาะปุ่มที่มองเห็นได้บนหน้าจอ เพื่อป้องกัน Error: element not interactable
                visible_headers = [el for el in header_search if el.is_displayed()]
                
                if visible_headers:
                    try:
                        visible_headers[0].click()
                    except:
                        driver.execute_script("arguments[0].click();", visible_headers[0])
                        
                    time.sleep(1.5)
                    search_input = driver.switch_to.active_element
                    if search_input and search_input.tag_name == 'input':
                        search_input.click()
                        search_input.clear()
                        
                        print("หน่วงเวลา 2 วินาทีเพื่อให้ช่องค้นหาพร้อมรับข้อมูล...")
                        time.sleep(2)
                        
                        search_input.send_keys(HName)
                        
                        print(f"[SUCCESS] พิมพ์ชื่อ '{HName}' ลงในช่องค้นหาหลักแล้ว (กำลังรอ Dropdown...)")
                        time.sleep(2.5)
                else:
                    print("[ERROR] ไม่พบช่องค้นหาหลักบนหน้า Salesforce")
                
            # --- ตรวจสอบผลลัพธ์ใน Dropdown ตามเงื่อนไข ---
            print("กำลังตรวจสอบผลลัพธ์ว่ามีรูป/คำว่า 'ลูกค้า' อยู่หน้าชื่อหรือไม่...")
            # XPath หาตัวเลือก (option) ที่มีชื่อลูกค้า และมีคำว่า "ลูกค้า" อยู่ด้วยกัน
            result_xpath = f"//*[@role='option' and contains(., '{HName}') and contains(., 'ลูกค้า')]"
            
            found_target = False
            for _ in range(5): # พยายามหาประมาณ 5 วินาที
                results = driver.find_elements(By.XPATH, result_xpath)
                if results:
                    for res in results:
                        if res.is_displayed():
                            print(f"✅ พบข้อมูล '{HName}' ที่เป็นประเภท 'ลูกค้า' แล้ว! กำลังคลิก...")
                            try:
                                res.click()
                            except:
                                driver.execute_script("arguments[0].click();", res)
                            found_target = True
                            break
                
                if found_target:
                    break
                time.sleep(1)
                
            if not found_target:
                print(f"❌ ไม่พบข้อมูล '{HName}' ที่เป็นประเภท 'ลูกค้า' ในระบบ")
                print("\n=======================================================")
                print("โปรแกรมหยุดชั่วคราว: กรุณาทำการค้นหาหรือแก้ไขข้อมูลด้วยตัวเอง (Manual)")
                input(">>> เมื่อคุณทำรายการด้วยตัวเองเสร็จแล้ว ให้มากดปุ่ม [Enter] ที่นี่เพื่อไปต่อ... <<<")
                print("=======================================================\n")
                
        except Exception as e:
            print(f"[ERROR] เกิดข้อผิดพลาดขณะค้นหา: {e}")
            
        print(f"\nกำลังค้นหาและคลิกลิงก์ชื่อ '{HName}' บนหน้าจอตามที่คุณต้องการ...")
        try:
            # ค้นหาลิงก์ (a tag) ที่มีข้อความตรงกับชื่อลูกค้า
            name_link_xpath = f"//a[@title='{HName}'] | //a[normalize-space(.)='{HName}'] | //a[contains(., '{HName}') and contains(@href, '/Account/')]"
            name_link = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, name_link_xpath))
            )
            print(f"✅ พบลิงก์ชื่อ '{HName}' แล้ว กำลังคลิก...")
            time.sleep(1)
            try:
                name_link.click()
            except:
                driver.execute_script("arguments[0].click();", name_link)
            print("✅ คลิกที่ชื่อลูกค้าสำเร็จ! รอโหลดหน้าข้อมูลเต็ม 5 วินาที...")
            time.sleep(5) # รอโหลดหน้า Account เต็ม
        except Exception as e:
            print(f"⚠️ ไม่พบลิงก์ชื่อ '{HName}' หรืออาจจะอยู่ในหน้าข้อมูลลูกค้าอยู่แล้ว ข้ามไปคลิกปุ่ม New Sales Contract...")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 4: รอหน้าลูกคัาโหลด และคลิกปุ่ม New Sales Contract
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 4: รอหน้าลูกคัาโหลด และคลิกปุ่ม New Sales Contract <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        print("\nกำลังรอหน้าเว็บโหลดและค้นหาปุ่ม 'New Sales Contract'...")
        try:
            # รอสูงสุด 15 วินาทีให้ปุ่ม New Sales Contract ปรากฏและสามารถคลิกได้
            btn_xpath = "//button[contains(., 'New Sales Contract')] | //a[contains(., 'New Sales Contract')] | //*[@title='New Sales Contract'] | //*[@name='New Sales Contract'] | //*[@name='New_Sales_Contract'] | //*[contains(@class, 'forceActionLink') and contains(., 'New Sales Contract')]"
            
            new_contract_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, btn_xpath))
            )
            
            print("✅ พบปุ่ม 'New Sales Contract' แล้ว! กำลังคลิก...")
            time.sleep(1) # หน่วงเวลาเล็กน้อยเพื่อให้หน้าจอเสถียร
            try:
                new_contract_btn.click()
            except:
                driver.execute_script("arguments[0].click();", new_contract_btn)
                
            print("[SUCCESS] คลิกปุ่ม 'New Sales Contract' เรียบร้อยแล้ว!")
            
        except Exception as e:
            print(f"❌ ไม่พบปุ่ม 'New Sales Contract' หรือเกิดข้อผิดพลาด: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 5: กรอกข้อมูลลงในฟอร์ม New Sales Contract
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 5: กรอกข้อมูลลงในฟอร์ม New Sales Contract <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        print("\nกำลังเตรียมข้อมูลสำหรับกรอกแบบฟอร์ม...")
        QStart_val = "1/4/2569"
        SEnd_val = "31/12/2569"
        
        # จัดการข้อมูลเจ้าหน้าที่และทีมขาย
        OfficerName = re.sub(r'[\d-]', '', ILeeder).strip()
        SalesTeamCode = re.sub(r'\D', '', ILeeder).strip()
        
        print("รอให้ฟอร์มโหลดเสร็จ (15 วินาที)...")
        time.sleep(15)
        
        def fill_field(label, text, field_type='text'):
            try:
                # หา base element ของฟิลด์นั้นๆ 
                xpath_base = f"(//*[self::label or self::span][contains(., '{label}')]/ancestor::*[contains(@class, 'slds-form-element') or contains(local-name(), 'lightning-')])[1]"
                
                if field_type == 'picklist':
                    btn = WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, f"{xpath_base}//button")))
                    driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn)
                    time.sleep(0.5)
                    btn.click()
                    time.sleep(1)
                    opt = WebDriverWait(driver, 3).until(EC.element_to_be_clickable((By.XPATH, f"//*[@role='option' and contains(., '{text}')]")))
                    opt.click()
                    print(f"✅ เลือก Dropdown '{label}' = {text}")
                    return
                
                # สำหรับ text และ lookup จะต้องพิมพ์ลง input
                inp = WebDriverWait(driver, 3).until(EC.presence_of_element_located((By.XPATH, f"{xpath_base}//input")))
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", inp)
                time.sleep(0.5)
                
                if field_type == 'lookup':
                    inp.click()
                    time.sleep(0.2)
                    inp.send_keys(Keys.CONTROL + "a")
                    inp.send_keys(Keys.DELETE)
                    
                    inp.send_keys(text)
                    time.sleep(2.5) # รอ Salesforce ค้นหาข้อมูล lookup
                    
                    # คลิกตัวเลือกแรกที่ตรงกับ text หรือมี role option
                    opt = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, f"//*[@role='option' and contains(., '{text}')]")))
                    opt.click()
                    print(f"✅ ค้นหาและเลือก Lookup '{label}' = {text}")
                else:
                    inp.click()
                    time.sleep(0.2)
                    inp.send_keys(Keys.CONTROL + "a")
                    inp.send_keys(Keys.DELETE)
                    inp.send_keys(text)
                    print(f"✅ กรอก '{label}' = {text}")
                    
            except Exception as e:
                print(f"❌ จัดการช่อง '{label}' ไม่สำเร็จ: ข้ามไปทำช่องถัดไป")

        print("กำลังเริ่มทยอยกรอกข้อมูล...")
        fill_field("ตัวย่อของส่วนหรือรหัสที่ทำการไปรษณีย์", DZipcode, 'text')
        fill_field("ชื่อเต็มของส่วน", FPostofiice, 'text')
        fill_field("ชื่อลูกค้าในใบเสนอราคา", HName, 'text')
        fill_field("ชื่อเจ้าหน้าที่", OfficerName, 'text')
        fill_field("เบอร์โทรเจ้าหน้าที่", JTel, 'text')
        fill_field("เบอร์โทรศัพท์ของส่วนหรือที่ทำการไปรษณีย์", JTel, 'text')
        fill_field("วันที่ปิด", QStart_val, 'text')
        fill_field("วันที่เริ่มต้นสัญญา", QStart_val, 'text')
        fill_field("วันที่สิ้นสุดสัญญา", SEnd_val, 'text')
        
        fill_field("ประเภทการเรียกเก็บค่าบริการ", "เงินสด", 'picklist')
        fill_field("รหัสทีมขาย", SalesTeamCode, 'lookup')
        fill_field("ผู้ลงนามเอกสารใบเสนอราคา", "Patcharaporn Pholdee", 'lookup')
        
        print("\n🎉 กรอกข้อมูลทั้งหมดเสร็จสมบูรณ์!")
        
        # ---------------------------------------------------------
        # ขั้นตอนที่ 6: กดปุ่มบันทึกและคลิกลิงก์ในข้อความแจ้งเตือน (Toast)
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 6: กดปุ่มบันทึกและคลิกลิงก์ในข้อความแจ้งเตือน (Toast) <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังกดปุ่ม 'บันทึก' (Save)...")
            # หาปุ่มที่มีข้อความ 'บันทึก' หรือ 'Save'
            save_btn_xpath = "//button[@name='SaveEdit' or @title='Save' or @title='บันทึก' or text()='บันทึก' or text()='Save']"
            save_btn = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, save_btn_xpath)))
            save_btn.click()
            print("✅ กดปุ่ม 'บันทึก' เรียบร้อยแล้ว")
            
            # รอข้อความแจ้งเตือนสีเขียว (Toast message)
            print("กำลังรอข้อความยืนยันการสร้าง (แถบสีเขียว)...")
            toast_link_xpath = "//*[contains(@class, 'toastMessage')]//a"
            
            # รอสูงสุด 15 วินาทีเพื่อให้ระบบบันทึกเสร็จและมีข้อความเด้งขึ้นมา
            toast_link = WebDriverWait(driver, 15).until(EC.element_to_be_clickable((By.XPATH, toast_link_xpath)))
            
            print("✅ พบข้อความยืนยันแล้ว! กำลังคลิกลิงก์ที่มีเส้นใต้...")
            try:
                toast_link.click()
            except:
                driver.execute_script("arguments[0].click();", toast_link)
                
            print("[SUCCESS] คลิกลิงก์เพื่อไปยังหน้ารายละเอียดสำเร็จ!")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกดปุ่มบันทึกหรือรอคลิกข้อความยืนยัน: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 7: รอหน้าโอกาสโหลด และคลิกปุ่ม 'กรอกรายการ Sales Contract'
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 7: รอหน้าโอกาสโหลด และคลิกปุ่ม 'กรอกรายการ Sales Contract' <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังรอหน้าโอกาสโหลดและค้นหาปุ่ม 'กรอกรายการ Sales Contract'...")
            
            # รอสูงสุด 15 วินาทีเพื่อให้ปุ่มปรากฏ
            btn_sales_contract_xpath = "//button[contains(., 'กรอกรายการ Sales Contract')] | //a[contains(., 'กรอกรายการ Sales Contract')] | //*[@title='กรอกรายการ Sales Contract'] | //*[@name='กรอกรายการ Sales Contract']"
            
            sales_contract_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, btn_sales_contract_xpath))
            )
            
            print("✅ พบปุ่ม 'กรอกรายการ Sales Contract' แล้ว! กำลังคลิก...")
            time.sleep(1.5) # หน่วงเวลาเล็กน้อยเพื่อให้หน้าจอโหลดเสร็จสมบูรณ์
            
            try:
                sales_contract_btn.click()
            except:
                driver.execute_script("arguments[0].click();", sales_contract_btn)
                
            print("[SUCCESS] คลิกปุ่ม 'กรอกรายการ Sales Contract' เรียบร้อยแล้ว!")
            
        except Exception as e:
            print(f"❌ ไม่พบปุ่ม 'กรอกรายการ Sales Contract' หรือเกิดข้อผิดพลาด: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 8: กรอกข้อมูลฟอร์ม 'กรอกรายการ Sales Contract'
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 8: กรอกข้อมูลฟอร์ม 'กรอกรายการ Sales Contract' <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        print("\nกำลังกรอกข้อมูลในหน้า 'กรอกรายการ Sales Contract'...")
        time.sleep(3) # รอหน้าฟอร์ม (Modal) โหลด
        
        try:
            # จัดการช่อง Service
            service_label = "Service (เลือกได้มากกว่า 1 รายการ)"
            service_xpath = f"(//*[self::label or self::span][contains(., '{service_label}')]/ancestor::*[contains(@class, 'slds-form-element') or contains(local-name(), 'lightning-')])[1]//input"
            
            service_inp = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, service_xpath)))
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", service_inp)
            time.sleep(0.5)
            
            service_inp.click()
            time.sleep(0.2)
            service_inp.send_keys(Keys.CONTROL + "a")
            service_inp.send_keys(Keys.DELETE)
            
            pyperclip.copy("a12")
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(2.5) # รอโหลดตัวเลือก
            
            # ค้นหาและคลิกตัวเลือกที่โผล่มา
            service_opt_xpath = "//*[@role='option' and (contains(., 'A12') or contains(., 'a12'))]"
            service_opt = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, service_opt_xpath)))
            service_opt.click()
            
            print("✅ กรอกและเลือก Service = 'a12' เรียบร้อยแล้ว")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกรอกช่อง Service: {e}")
            
        try:
            # จัดการช่อง VAT เพื่อระบุใบเสนอราคา
            vat_label = "VAT เพื่อระบุใบเสนอราคา"
            vat_xpath = f"(//*[self::label or self::span][contains(., '{vat_label}')]/ancestor::*[contains(@class, 'slds-form-element') or contains(local-name(), 'lightning-')])[1]//button"
            
            vat_btn = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, vat_xpath)))
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", vat_btn)
            time.sleep(0.5)
            vat_btn.click()
            time.sleep(1)
            
            vat_opt_xpath = "//*[@role='option' and contains(., 'ราคาปกติ (Non vat)')]"
            vat_opt = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, vat_opt_xpath)))
            vat_opt.click()
            
            print("✅ เลือก VAT = 'ราคาปกติ (Non vat)' เรียบร้อยแล้ว")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกรอกช่อง VAT: {e}")
            
        try:
            # จัดการช่อง ประเภทสัญญา
            contract_type_label = "ประเภทสัญญา"
            contract_type_xpath = f"(//*[self::label or self::span][contains(., '{contract_type_label}')]/ancestor::*[contains(@class, 'slds-form-element') or contains(local-name(), 'lightning-')])[1]//button"
            
            contract_type_btn = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, contract_type_xpath)))
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", contract_type_btn)
            time.sleep(0.5)
            contract_type_btn.click()
            time.sleep(1)
            
            # ค้นหาตัวเลือกที่มีคำว่า ระบุขั้นต่ำ และ เดือน
            contract_type_opt_xpath = "//*[@role='option' and contains(., 'ระบุขั้นต่ำ') and contains(., 'เดือน')]"
            contract_type_opt = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, contract_type_opt_xpath)))
            contract_type_opt.click()
            
            print("✅ เลือก ประเภทสัญญา = 'ระบุขั้นต่ำต่อเดือน' เรียบร้อยแล้ว")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกรอกช่อง ประเภทสัญญา: {e}")
            
        try:
            # จัดการช่อง พื้นที่บริการ (Sales Contract)
            area_label = "พื้นที่บริการ (Sales Contract)"
            area_xpath = f"(//*[self::label or self::span][contains(., '{area_label}')]/ancestor::*[contains(@class, 'slds-form-element') or contains(local-name(), 'lightning-')])[1]//button"
            
            area_btn = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, area_xpath)))
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", area_btn)
            time.sleep(0.5)
            area_btn.click()
            time.sleep(1)
            
            area_opt_xpath = "//*[@role='option' and contains(., 'ทั่วประเทศ')]"
            area_opt = WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.XPATH, area_opt_xpath)))
            area_opt.click()
            print("✅ เลือก พื้นที่บริการ = 'ทั่วประเทศ' เรียบร้อยแล้ว")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกรอกช่อง พื้นที่บริการ: {e}")
            
        try:
            # จัดการช่อง ราคามาตรฐาน ต่อหน่วย
            price_label = "ราคามาตรฐาน ต่อหน่วย"
            price_xpath = f"(//*[self::label or self::span][contains(., '{price_label}')]/ancestor::*[contains(@class, 'slds-form-element') or contains(local-name(), 'lightning-')])[1]//input"
            
            price_inp = WebDriverWait(driver, 5).until(EC.presence_of_element_located((By.XPATH, price_xpath)))
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", price_inp)
            time.sleep(0.5)
            
            price_inp.click()
            time.sleep(0.2)
            price_inp.send_keys(Keys.CONTROL + "a")
            price_inp.send_keys(Keys.DELETE)
            
            pyperclip.copy(MPrice)
            pyautogui.hotkey('ctrl', 'v')
            
            print(f"✅ กรอก ราคามาตรฐาน ต่อหน่วย = {MPrice} เรียบร้อยแล้ว")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกรอกช่อง ราคามาตรฐาน ต่อหน่วย: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 9: กดปุ่มบันทึกในหน้า 'กรอกรายการ Sales Contract'
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 9: กดปุ่มบันทึกในหน้า 'กรอกรายการ Sales Contract' <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังค้นหาและกดปุ่ม 'บันทึก' (Save)...")
            time.sleep(1)
            
            save_sc_btns = WebDriverWait(driver, 5).until(
                EC.presence_of_all_elements_located((By.XPATH, "//button[contains(., 'บันทึก') or contains(., 'Save') or @title='Save' or @name='SaveEdit']"))
            )
            
            clicked = False
            for btn in reversed(save_sc_btns):
                if btn.is_displayed():
                    try:
                        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn)
                        time.sleep(0.5)
                        btn.click()
                        clicked = True
                        print("✅ กดปุ่ม 'บันทึก' สำหรับ Sales Contract เรียบร้อยแล้ว")
                        break
                    except:
                        pass
            
            if not clicked:
                print("❌ ไม่พบปุ่ม 'บันทึก' ที่สามารถกดได้บนหน้าจอ")
                
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกดปุ่มบันทึก: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 10: คลิกปุ่ม 'ส่งเพื่อการอนุมัติ' และกดยืนยัน 'ส่ง'
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 10: คลิกปุ่ม 'ส่งเพื่อการอนุมัติ' และกดยืนยัน 'ส่ง' <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังรอหน้าจอโหลดเพื่อคลิกปุ่ม 'ส่งเพื่อการอนุมัติ'...")
            time.sleep(3) # หน่วงเวลาให้ฟอร์มปิดและหน้าต่าง Opportunity อัปเดต
            
            submit_approval_xpath = "//button[@name='Submit' or @title='Submit for Approval' or @title='ส่งเพื่อการอนุมัติ' or contains(text(), 'ส่งเพื่อการอนุมัติ') or contains(text(), 'Submit for Approval')]"
            submit_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, submit_approval_xpath))
            )
            
            print("✅ พบปุ่ม 'ส่งเพื่อการอนุมัติ' แล้ว! กำลังคลิก...")
            try:
                submit_btn.click()
            except:
                driver.execute_script("arguments[0].click();", submit_btn)
                
            print("✅ คลิกปุ่ม 'ส่งเพื่อการอนุมัติ' เรียบร้อยแล้ว")
            
            # รอหน้าต่าง popup 'ส่งเพื่อการอนุมัติ' เด้งขึ้นมา แล้วกด 'ส่ง'
            print("กำลังรอหน้าต่างยืนยันการส่ง...")
            time.sleep(2)
            
            # หาปุ่ม 'ส่ง' ที่เป็นปุ่มหลัก (primary button/brand) ในหน้าต่าง Modal
            final_submit_xpath = "//button[(contains(., 'ส่ง') or contains(., 'Submit')) and contains(@class, 'slds-button_brand')]"
            final_submit_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, final_submit_xpath))
            )
            
            final_submit_btn.click()
            print("[SUCCESS] กดปุ่ม 'ส่ง' (Submit) ยืนยันเรียบร้อยแล้ว!")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในขั้นตอนการส่งอนุมัติ: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 11: คลิก Tab 'Quotation' และเลือกลิงก์ 'ชื่อใบเสนอราคา'
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 11: คลิก Tab 'Quotation' และเลือกลิงก์ 'ชื่อใบเสนอราคา' <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังเปลี่ยนไปยัง Tab 'Quotation'...")
            time.sleep(4) # รอหน้าเว็บรีเฟรชหรือโหลดหลังจากส่งอนุมัติ
            
            # หา Tab ที่ชื่อ 'Quotation'
            quotation_tab_xpath = "//a[contains(., 'Quotation') or @title='Quotation' or @data-label='Quotation']"
            quotation_tab = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, quotation_tab_xpath))
            )
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", quotation_tab)
            time.sleep(0.5)
            quotation_tab.click()
            print("✅ คลิก Tab 'Quotation' แล้ว รอโหลดตาราง...")
            time.sleep(2)
            
            print("กำลังค้นหาลิงก์ 'ชื่อใบเสนอราคา'...")
            
            # หารูปแบบที่เป็นชื่อใบเสนอราคา เช่น "2569/07/0000000119 - 01" ที่มีเครื่องหมาย " - "
            quotation_link_xpath = "//a[contains(text(), '/') and contains(text(), ' - ')] | //a[contains(@class, 'flex-wrap') and contains(text(), ' - ')]"
            
            quotation_link = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, quotation_link_xpath))
            )
            quotation_name = quotation_link.text
            
            print(f"✅ พบชื่อใบเสนอราคา: '{quotation_name}' กำลังคลิก...")
            
            try:
                quotation_link.click()
            except:
                driver.execute_script("arguments[0].click();", quotation_link)
                
            print("[SUCCESS] คลิกเลือกใบเสนอราคาเรียบร้อยแล้ว!")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการเข้าหน้า Quotation หรือคลิกชื่อใบเสนอราคา: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 12: คลิกปุ่ม 'ส่งเพื่อการอนุมัติ' ของใบเสนอราคา
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 12: คลิกปุ่ม 'ส่งเพื่อการอนุมัติ' ของใบเสนอราคา <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังรอเพื่อคลิกปุ่ม 'ส่งเพื่อการอนุมัติ' ของใบเสนอราคา...")
            time.sleep(3) # รอหน้า Quotation โหลด
            
            submit_quote_xpath = "//button[@name='Submit' or @title='Submit for Approval' or @title='ส่งเพื่อการอนุมัติ' or contains(text(), 'ส่งเพื่อการอนุมัติ') or contains(text(), 'Submit for Approval')]"
            submit_quote_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, submit_quote_xpath))
            )
            
            print("✅ พบปุ่ม 'ส่งเพื่อการอนุมัติ' แล้ว! กำลังคลิก...")
            try:
                submit_quote_btn.click()
            except:
                driver.execute_script("arguments[0].click();", submit_quote_btn)
                
            print("✅ คลิกปุ่ม 'ส่งเพื่อการอนุมัติ' เรียบร้อยแล้ว")
            
            print("กำลังรอหน้าต่างยืนยันการส่งของใบเสนอราคา...")
            time.sleep(2)
            
            try:
                # ถ้ามี popup เด้งขึ้นมาให้กดยืนยัน (เหมือนหน้า Opportunity)
                final_quote_submit_xpath = "//button[(contains(., 'ส่ง') or contains(., 'Submit')) and contains(@class, 'slds-button_brand')]"
                final_quote_submit_btn = WebDriverWait(driver, 3).until(
                    EC.element_to_be_clickable((By.XPATH, final_quote_submit_xpath))
                )
                final_quote_submit_btn.click()
                print("[SUCCESS] กดปุ่ม 'ส่ง' (Submit) ของใบเสนอราคายืนยันเรียบร้อยแล้ว!")
            except:
                print("ไม่มีหน้าต่าง Popup เด้งขึ้นมา หรือถูกข้ามไปโดยอัตโนมัติ")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกดปุ่ม 'ส่งเพื่อการอนุมัติ' ของใบเสนอราคา: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 13: ตรวจสอบ 'กำหนดให้แก่' และกด 'อนุมัติ'
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 13: ตรวจสอบ 'กำหนดให้แก่' และกด 'อนุมัติ' <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังตรวจสอบตาราง 'ประวัติการอนุมัติ'...")
            time.sleep(3) # รอให้ตารางอัปเดตหลังจากเพิ่งส่งอนุมัติ
            
            # ดึงข้อมูลจากแถวแรกของตารางประวัติการอนุมัติ
            table_row_xpath = "(//article[contains(., 'ประวัติการอนุมัติ') or contains(., 'Approval History')]//table/tbody/tr)[1]"
            first_row = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, table_row_xpath))
            )
            
            row_text = first_row.text
            print(f"ข้อมูลในแถวแรก: '{row_text}'")
            
            if "Patcharaporn Pholdee" in row_text:
                print("✅ พบ 'Patcharaporn Pholdee' ในช่องกำหนดให้แก่! กำลังกดปุ่ม 'อนุมัติ'...")
                
                # หาปุ่ม 'อนุมัติ' ที่อยู่ในกล่องประวัติการอนุมัติ
                approve_btn_xpath = "//button[@name='Approve' or @title='Approve' or @title='อนุมัติ' or text()='อนุมัติ' or text()='Approve'] | //a[@title='อนุมัติ' or @name='Approve' or text()='อนุมัติ']"
                approve_btn = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, approve_btn_xpath))
                )
                
                driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", approve_btn)
                time.sleep(0.5)
                
                try:
                    approve_btn.click()
                except:
                    driver.execute_script("arguments[0].click();", approve_btn)
                    
                print("[SUCCESS] กดปุ่ม 'อนุมัติ' ในหน้าจอหลักเรียบร้อยแล้ว!")
                
                # รอหน้าต่าง Popup ยืนยันการอนุมัติ
                print("กำลังรอหน้าต่างยืนยันการอนุมัติ...")
                time.sleep(2)
                
                try:
                    # หาปุ่ม 'อนุมัติ' ที่เป็นปุ่มหลักใน Popup
                    final_approve_xpath = "//button[(contains(., 'อนุมัติ') or contains(., 'Approve')) and contains(@class, 'slds-button_brand')]"
                    final_approve_btn = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, final_approve_xpath))
                    )
                    final_approve_btn.click()
                    print("[SUCCESS] กดยืนยัน 'อนุมัติ' ในหน้าต่าง Popup เรียบร้อยแล้ว!")
                except Exception as e:
                    print(f"ไม่มีหน้าต่าง Popup เด้งขึ้นมา หรือเกิดข้อผิดพลาด: {e}")
                
            else:
                print("❌ 'กำหนดให้แก่' ไม่ใช่ Patcharaporn Pholdee หรือไม่พบชื่อ")
                print("⚠️ โปรแกรมหยุดทำงานชั่วขณะ กำลังแสดงหน้าต่างแจ้งเตือน...")
                
                # แสดง Popup แจ้งเตือนของระบบ Windows
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, f"ผู้ที่ต้องอนุมัติไม่ใช่ Patcharaporn Pholdee\n\nข้อมูลในแถวปัจจุบัน:\n{row_text}\n\nกรุณาตรวจสอบหน้าจอด้วยตนเอง", "แจ้งเตือนจากบอท (Salesforce)", 48)
                
                # หยุดรอให้ผู้ใช้กด Enter ใน Terminal
                input("\n[PAUSED] กรุณาจัดการด้วยตนเองบนหน้าจอ บอทหยุดรออยู่... \nหากเรียบร้อยแล้ว ให้กลับมากดปุ่ม 'Enter' ที่นี่เพื่อรันโค้ดต่อไป: ")
                
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการตรวจสอบชื่อ หรือกดปุ่ม 'อนุมัติ': {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 14: คลิกปุ่ม 'Create PDF'
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 14: คลิกปุ่ม 'Create PDF' <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังรอให้หน้าจออัปเดตและค้นหาปุ่ม 'Create PDF'...")
            time.sleep(3) # รอให้หน้าจอรีเฟรชหลังจากอนุมัติ
            
            # หาปุ่ม 'Create PDF' 
            create_pdf_xpath = "//button[@name='Create_PDF' or @title='Create PDF' or text()='Create PDF' or contains(text(), 'Create PDF')] | //a[@title='Create PDF' or text()='Create PDF']"
            create_pdf_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, create_pdf_xpath))
            )
            
            print("✅ พบปุ่ม 'Create PDF' แล้ว! กำลังคลิก...")
            try:
                create_pdf_btn.click()
            except:
                driver.execute_script("arguments[0].click();", create_pdf_btn)
                
            print("[SUCCESS] กดปุ่ม 'Create PDF' เรียบร้อยแล้ว!")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกดปุ่ม 'Create PDF': {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 15: คลิกปุ่ม 'ดาวน์โหลด' เอกสาร PDF
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 15: คลิกปุ่ม 'ดาวน์โหลด' เอกสาร PDF <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังรอหน้าจอแสดงเอกสาร PDF โหลด และค้นหาปุ่ม 'ดาวน์โหลด'...")
            time.sleep(5) # รอเอกสาร PDF ถูกสร้างและโหลดขึ้นมาแสดง
            
            # หาปุ่มไอคอน 'ดาวน์โหลด' (Download) จากหลายๆ รูปแบบ (Title, Aria-label, Icon-name)
            download_btn_xpath = "//button[@title='Download' or @title='ดาวน์โหลด' or @aria-label='Download' or @title='ดาวน์โหลดไฟล์'] | //a[@title='Download' or @title='ดาวน์โหลด'] | //lightning-icon[contains(@icon-name, 'download')]/ancestor::button | //*[@data-key='download' or @data-type='download']/ancestor::button"
            
            download_btn = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, download_btn_xpath))
            )
            
            print("✅ พบปุ่ม 'ดาวน์โหลด' (ไอคอนลูกศรลง) แล้ว! กำลังคลิก...")
            try:
                download_btn.click()
            except:
                driver.execute_script("arguments[0].click();", download_btn)
                
            print("[SUCCESS] กดดาวน์โหลดเอกสาร PDF เรียบร้อยแล้ว!")
            
            # หน่วงเวลาเล็กน้อยเพื่อให้เบราว์เซอร์ดาวน์โหลดไฟล์เสร็จ
            time.sleep(3)
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการค้นหาหรือกดปุ่ม 'ดาวน์โหลด': {e}")
            print("💡 หากปุ่มนี้อยู่ในกรอบหน้าต่างซ้อน (IFrame) อาจต้องเขียนโค้ดเพิ่มเพื่อสลับโฟกัสเข้าไปใน IFrame ก่อนครับ")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 16: จัดการหน้าต่าง 'Save As' ของ Windows
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 16: จัดการหน้าต่าง 'Save As' ของ Windows <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังรอหน้าต่าง 'Save As' เด้งขึ้นมา...")
            time.sleep(3) # รอให้หน้าต่าง OS Save As แสดงขึ้นมาอย่างสมบูรณ์
            
            # เมื่อหน้าต่าง Save As เปิดขึ้นมา ปกติเคอร์เซอร์จะโฟกัสและคลุมดำที่ช่อง File name ไว้อยู่แล้ว
            # กด Ctrl+C เพื่อคัดลอกชื่อไฟล์นั้นมาไว้ใน Clipboard
            pyautogui.hotkey('ctrl', 'c')
            time.sleep(0.5)
            
            # นำชื่อไฟล์จาก Clipboard มาเก็บในตัวแปร FNSaveAs
            FNSaveAs = pyperclip.paste().strip()
            print(f"✅ คัดลอกชื่อไฟล์เริ่มต้นได้แล้ว: FNSaveAs = '{FNSaveAs}'")
            
            # กำหนดโฟลเดอร์ปลายทางเป็น Downloads เสมอ
            import os
            downloads_folder = os.path.join(os.path.expanduser('~'), 'Downloads')
            
            # ประกอบ Path เต็มเพื่อให้ชัวร์ว่าเซฟลง Downloads แน่นอน (เช่น C:\Users\Username\Downloads\filename)
            full_save_path = os.path.join(downloads_folder, FNSaveAs)
            
            # เอา Path เต็มใส่ Clipboard เพื่อเตรียมวาง
            pyperclip.copy(full_save_path)
            
            # กด Ctrl+V เพื่อวาง Path เต็มๆ ทับชื่อเดิมในช่อง File name
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.5)
            
            # กด Enter เพื่อยืนยันการ Save
            pyautogui.press('enter')
            print(f"[SUCCESS] บันทึกไฟล์เสร็จสิ้น ไปที่: {full_save_path}")
            
            time.sleep(2) # หน่วงเวลาให้ไฟล์ถูกบันทึกลงเครื่องจนเสร็จ
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในหน้าต่าง Save As: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 17: กลับไปที่หน้า 'โอกาส' (Opportunity)
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 17: กลับไปที่หน้า 'โอกาส' (Opportunity) <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังกลับไปที่ Tab หน้าโอกาส (Opportunity)...")
            time.sleep(1)
            
            # ค้นหา Tab ของ Opportunity ในแถบด้านบนของ Salesforce 
            # (สังเกตจากไอคอน standard:opportunity หรือชื่อที่มีเครื่องหมาย /)
            opp_tab_xpath = "//ul[@role='tablist']//a[@role='tab' and .//lightning-icon[contains(@icon-name, 'opportunity')]] | //ul[@role='tablist']//a[@role='tab' and contains(@title, '/00') and not(contains(@title, 'Print')) and not(contains(@title, 'Quote'))]"
            
            opp_tabs = WebDriverWait(driver, 5).until(
                EC.presence_of_all_elements_located((By.XPATH, opp_tab_xpath))
            )
            
            if opp_tabs:
                # เลือก Tab โอกาส (ถ้ามีหลายอัน จะเลือกอันล่าสุดที่เปิด)
                opp_tab = opp_tabs[-1] 
                print(f"✅ พบ Tab หน้าโอกาสแล้ว (ชื่อ: {opp_tab.get_attribute('title')}) กำลังคลิก...")
                try:
                    opp_tab.click()
                except:
                    driver.execute_script("arguments[0].click();", opp_tab)
                
                print("[SUCCESS] กลับมาที่หน้าโอกาสเรียบร้อยแล้ว!")
            else:
                print("❌ ไม่พบ Tab โอกาสในแถบนำทาง")
                
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการคลิก Tab โอกาส: {e}")
            print("💡 กำลังใช้ลิงก์จาก Google Sheets โหลดหน้าโอกาสโดยตรงแทน...")
            try:
                driver.get(val_C)
                time.sleep(3)
            except:
                pass
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 18: คลิกเมนู 'Attachments' ในหน้าโอกาส
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 18: คลิกเมนู 'Attachments' ในหน้าโอกาส <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังค้นหาและคลิกเมนู 'Attachments'...")
            time.sleep(3) # รอให้หน้าโอกาสโหลดขึ้นมาอย่างสมบูรณ์
            
            # หา Tab ที่ชื่อ 'Attachments'
            attachments_tab_xpath = "//a[contains(., 'Attachments') or @title='Attachments' or @data-label='Attachments']"
            attachments_tab = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, attachments_tab_xpath))
            )
            
            # เลื่อนหน้าจอไปที่ Tab (เผื่อถูกบดบัง)
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", attachments_tab)
            time.sleep(0.5)
            
            try:
                attachments_tab.click()
            except:
                driver.execute_script("arguments[0].click();", attachments_tab)
                
            print("✅ คลิกเมนู 'Attachments' เรียบร้อยแล้ว!")
            
            print("กำลังรอให้ส่วนของ 'เอกสารแนบ' โหลดขึ้นมา...")
            # รอจนกว่าปุ่ม 'อัปโหลดแฟ้ม' (Upload Files) ที่อยู่ข้างๆ คำว่า 'ใบเสนอราคา' จะโหลดขึ้นมา
            upload_btn_xpath = "//*[contains(text(), 'ใบเสนอราคา')]/following::*[contains(text(), 'อัปโหลดแฟ้ม') or contains(text(), 'Upload Files')]"
            
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, upload_btn_xpath))
            )
            print("✅ ส่วน 'เอกสารแนบ' โหลดสมบูรณ์แล้ว! พร้อมทำงานขั้นตอนต่อไป")
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการคลิกเมนู 'Attachments' หรือรอโหลดเอกสารแนบ: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 19: คลิกปุ่ม 'อัปโหลดแฟ้ม' (ใบเสนอราคา)
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 19: คลิกปุ่ม 'อัปโหลดแฟ้ม' (ใบเสนอราคา) <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังกดปุ่ม 'อัปโหลดแฟ้ม' ของใบเสนอราคา...")
            
            upload_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, upload_btn_xpath))
            )
            
            # คลิกปุ่มอัปโหลด (อาจเปิดหน้าต่าง Open Dialog ของ Windows ขึ้นมา)
            try:
                upload_btn.click()
            except:
                driver.execute_script("arguments[0].click();", upload_btn)
                
            print("✅ กดปุ่ม 'อัปโหลดแฟ้ม' เรียบร้อยแล้ว!")
            time.sleep(2) # รอหน้าต่างเลือกไฟล์ (Open Dialog) ของระบบปฏิบัติการเด้งขึ้นมา
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกดปุ่ม 'อัปโหลดแฟ้ม': {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 20: จัดการหน้าต่าง Open ของระบบปฏิบัติการ (เลือกไฟล์อัปโหลด)
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 20: จัดการหน้าต่าง Open ของระบบปฏิบัติการ (เลือกไฟล์อัปโหลด) <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print(f"\nกำลังจัดการหน้าต่าง 'Open' เพื่ออัปโหลดไฟล์: {FNSaveAs}...")
            time.sleep(2) # เผื่อเวลาให้หน้าต่าง Open แสดงขึ้นมาและพร้อมรับคำสั่งคีย์บอร์ด
            
            # ตรวจสอบว่ามีตัวแปร full_save_path หรือไม่ (ถ้าไม่มีให้สร้างใหม่จาก FNSaveAs)
            if 'full_save_path' not in locals():
                import os
                downloads_folder = os.path.join(os.path.expanduser('~'), 'Downloads')
                full_save_path = os.path.join(downloads_folder, FNSaveAs)
            
            # คัดลอก Path ของไฟล์ที่เราเพิ่งบันทึกไว้ นำไปใส่ Clipboard
            pyperclip.copy(full_save_path)
            
            # กด Ctrl+V เพื่อวาง Path ลงในช่อง 'File name' ของหน้าต่าง Open
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(1)
            
            # กด Enter เพื่อยืนยันการเลือกไฟล์ (เทียบเท่ากับการกดปุ่ม 'Open')
            pyautogui.press('enter')
            print(f"[SUCCESS] วางที่อยู่ไฟล์และกดปุ่ม 'Open' เรียบร้อยแล้ว!")
            
            print("กำลังให้ระบบปฏิบัติการจัดการอัปโหลดไฟล์สักครู่...")
            time.sleep(3) # หน่วงเวลาเพื่อให้หน้าต่างเริ่มอัปโหลดของ Salesforce แสดงขึ้นมา
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการเลือกไฟล์สำหรับอัปโหลด: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 21: รออัปโหลดเสร็จ (เครื่องหมายถูก) และกด 'เสร็จสิ้น' (ถ้ามี)
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 21: รออัปโหลดเสร็จ (เครื่องหมายถูก) และกด 'เสร็จสิ้น' (ถ้ามี) <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังรอให้ Salesforce อัปโหลดไฟล์จนเสร็จสมบูรณ์...")
            
            # รอจนกว่าไอคอนเครื่องหมายถูกสีเขียว (Success) จะปรากฏขึ้น
            success_icon_xpath = "//lightning-icon[contains(@icon-name, 'success') or contains(@class, 'success')] | //*[contains(text(), '100%')]"
            
            WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, success_icon_xpath))
            )
            print("✅ พบเครื่องหมายถูกสีเขียว อัปโหลดไฟล์สำเร็จแล้ว!")
            
            # ตรวจสอบว่ามีหน้าต่าง Popup ที่มีปุ่ม 'เสร็จสิ้น' (Done) ให้กดปิดหรือไม่
            try:
                done_btn_xpath = "//button[contains(., 'เสร็จสิ้น') or contains(., 'Done')]"
                done_btn = driver.find_element(By.XPATH, done_btn_xpath)
                
                if done_btn.is_displayed():
                    print("✅ พบปุ่ม 'เสร็จสิ้น' ในหน้าต่าง Popup กำลังคลิกเพื่อปิด...")
                    driver.execute_script("arguments[0].click();", done_btn)
                    print("[SUCCESS] กดปุ่ม 'เสร็จสิ้น' เรียบร้อยแล้ว!")
                    time.sleep(2)
            except:
                # ถ้าไม่เจอปุ่ม เสร็จสิ้น แปลว่ามันอัปโหลดเสร็จบนหน้าจอหลักเลย (เหมือนในรูป)
                print("💡 ไม่มีหน้าต่าง Popup ให้กด 'เสร็จสิ้น' (ระบบบันทึกบนหน้าจอหลักเรียบร้อย)")
                time.sleep(1)
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการรอโหลดเครื่องหมายถูกหรือกดปุ่ม: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 22: กลับไปคลิก Tab 'รายละเอียด'
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 22: กลับไปคลิก Tab 'รายละเอียด' <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังกลับไปคลิกเมนู 'รายละเอียด'...")
            
            # หา Tab ที่ชื่อ 'รายละเอียด' หรือ 'Details'
            details_tab_xpath = "//a[contains(., 'รายละเอียด') or @title='รายละเอียด' or @data-label='รายละเอียด' or contains(., 'Details')]"
            
            details_tab = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, details_tab_xpath))
            )
            
            # เลื่อนหน้าจอไปที่ Tab (เผื่อถูกบดบัง)
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", details_tab)
            time.sleep(0.5)
            
            try:
                details_tab.click()
            except:
                driver.execute_script("arguments[0].click();", details_tab)
                
            print("✅ คลิกเมนู 'รายละเอียด' เรียบร้อยแล้ว!")
            time.sleep(2) # รอหน้ารายละเอียดโหลด
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการคลิกเมนู 'รายละเอียด': {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 23: กดปุ่มรูปดินสอเพื่อแก้ไขฟิลด์ 'ชั้น' (Stage)
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 23: กดปุ่มรูปดินสอเพื่อแก้ไขฟิลด์ 'ชั้น' (Stage) <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังค้นหาปุ่มแก้ไข (รูปดินสอ) ที่ฟิลด์ 'ชั้น'...")
            
            # ค้นหาปุ่มแก้ไข (Edit) ที่อยู่ถัดจากคำว่า 'ชั้น' หรือใช้ title ตรงๆ
            edit_stage_btn_xpath = "//*[contains(text(), 'ชั้น')]/following::button[contains(@title, 'แก้ไข') or contains(@title, 'Edit')] | //button[@title='แก้ไข ขั้น' or @title='Edit Stage']"
            
            edit_stage_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, edit_stage_btn_xpath))
            )
            
            # เลื่อนหน้าจอไปที่ปุ่มดินสอ (ป้องกันปุ่มโดนแถบเมนูด้านบนบัง)
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", edit_stage_btn)
            time.sleep(0.5)
            
            try:
                edit_stage_btn.click()
            except:
                driver.execute_script("arguments[0].click();", edit_stage_btn)
                
            print("✅ กดปุ่มรูปดินสอที่ฟิลด์ 'ชั้น' เรียบร้อยแล้ว!")
            time.sleep(2) # รอให้ฟอร์มแก้ไขโหลดขึ้นมา
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการกดปุ่มแก้ไขฟิลด์ 'ชั้น': {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 24: เลือก 'ปิดการขายสำเร็จ' และกด 'บันทึก'
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 24: เลือก 'ปิดการขายสำเร็จ' และกด 'บันทึก' <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังเปลี่ยนสถานะ 'ชั้น' เป็น 'ปิดการขายสำเร็จ'...")
            
            # หาปุ่ม Dropdown ของ 'ชั้น' แล้วคลิกให้กางออก
            stage_dropdown_xpath = "//label[contains(text(), 'ชั้น')]/following-sibling::div//button | //span[contains(text(), 'ชั้น')]/../following-sibling::div//a | //button[contains(@aria-label, 'ชั้น')]"
            
            stage_dropdown = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, stage_dropdown_xpath))
            )
            
            # เลื่อนจอลงมานิดหน่อยให้ชัวร์ว่าไม่โดนบัง
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", stage_dropdown)
            time.sleep(0.5)
            
            driver.execute_script("arguments[0].click();", stage_dropdown)
            time.sleep(1) # รอเมนูตัวเลือกกางออก
            
            # ค้นหาและคลิกตัวเลือก 'ปิดการขายสำเร็จ' (Closed Won)
            closed_won_xpath = "//lightning-base-combobox-item//span[@title='ปิดการขายสำเร็จ' or contains(text(), 'ปิดการขายสำเร็จ') or contains(text(), 'Closed Won')]"
            
            closed_won_option = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, closed_won_xpath))
            )
            driver.execute_script("arguments[0].click();", closed_won_option)
            print("✅ เลือกสถานะ 'ปิดการขายสำเร็จ' เรียบร้อยแล้ว!")
            time.sleep(1)
            
            # ค้นหาและกดปุ่ม 'บันทึก' (Save) ที่อยู่ด้านล่าง
            save_btn_xpath = "//button[@name='SaveEdit' or contains(text(), 'บันทึก') or contains(text(), 'Save')]"
            save_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, save_btn_xpath))
            )
            driver.execute_script("arguments[0].click();", save_btn)
            
            print("[SUCCESS] กดปุ่ม 'บันทึก' สำเร็จแล้ว!")
            time.sleep(4) # หน่วงเวลาให้ Salesforce โหลดหน้าจอและอัปเดตข้อมูลเสร็จสิ้น
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการเปลี่ยนสถานะเป็น 'ปิดการขายสำเร็จ' หรือบันทึก: {e}")
            
        # ---------------------------------------------------------
        # ขั้นตอนที่ 25: ปิด Tab ลูกค้าปัจจุบัน (X)
        print("\n=======================================================")
        print(">>> 🔄 ขั้นตอนที่ 25: ปิด Tab ลูกค้าปัจจุบัน (X) <<<")
        print("=======================================================")
        # ---------------------------------------------------------
        try:
            print("\nกำลังปิด Tab พื้นที่ทำงานของลูกค้าปัจจุบัน...")
            
            # หาปุ่ม 'ปิด' (Close) ของ Tab ที่กำลัง Active อยู่ หรือปุ่มที่มีชื่อลูกค้า
            close_tab_btn_xpath = "//li[contains(@class, 'slds-is-active')]//button[contains(@title, 'Close') or contains(@title, 'ปิด')]"
            close_tab_btn_alt = f"//button[contains(@title, 'ปิด {HName}') or contains(@title, 'Close {HName}')]"
            
            close_tab_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, f"{close_tab_btn_xpath} | {close_tab_btn_alt}"))
            )
            
            # ใช้ JavaScript คลิกเพื่อหลีกเลี่ยงปัญหาปุ่มถูกบัง
            driver.execute_script("arguments[0].click();", close_tab_btn)
            print(f"✅ ปิด Tab รายการลูกค้า '{HName}' เรียบร้อยแล้ว!")
            time.sleep(2) # รอให้ Tab ปิดสนิท
            
        except Exception as e:
            print(f"❌ เกิดข้อผิดพลาดในการปิด Tab รายการ: {e}")
            
    # ให้โปรแกรมรันค้างไว้ เพื่อดูผลลัพธ์หรือเขียนโค้ดทำงานต่อจากตรงนี้
    print("\nBrowser จะเปิดค้างไว้ คุณสามารถเริ่มเขียนโค้ดเพื่อควบคุมหน้าจอต่อจากตรงนี้ได้")
    print("กด Ctrl+C ในหน้าต่าง Terminal (Console) เพื่อปิดโปรแกรม")
    
    while True:
        time.sleep(1)
        

import customtkinter as ctk
import threading
import sys

stop_requested = False
is_paused = False
user_submitted_otp = ""

class TextRedirector(object):
    def __init__(self, widget):
        self.widget = widget
        
    def write(self, string):
        # We need to use after() to insert into tkinter from a thread safely
        self.widget.after(0, self._write, string)
        
    def _write(self, string):
        self.widget.insert(ctk.END, string)
        self.widget.see(ctk.END)
        
    def flush(self):
        pass

def run_bot_thread(app_instance):
    global stop_requested
    global is_paused
    global user_submitted_otp
    stop_requested = False
    is_paused = False
    user_submitted_otp = ""
    try:
        login_salesforce(app_instance)
    except Exception as e:
        print(f"\n🛑 บอทหยุดการทำงาน: {e}")
    finally:
        app_instance.start_btn.configure(state="normal")

is_paused = False
user_submitted_otp = ""
stop_requested = False

class BotApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Salesforce Autofill Bot")
        self.geometry("700x550")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Header
        self.label = ctk.CTkLabel(self, text="🤖 Salesforce Automation Bot", font=("Roboto", 24, "bold"))
        self.label.pack(pady=(20, 10))
        
        # Buttons Frame
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=10)
        
        self.pr_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.pr_frame.pack(pady=5)
        
        self.pause_btn = ctk.CTkButton(
            self.pr_frame, text="⏸️ Pause", command=self.pause_bot, 
            fg_color="#ffc107", hover_color="#e0a800", text_color="black", 
            font=("Roboto", 14, "bold"), width=120
        )
        self.pause_btn.pack(side="left", padx=10)
        
        self.resume_btn = ctk.CTkButton(
            self.pr_frame, text="▶️ Resume", command=self.resume_bot, 
            fg_color="#17a2b8", hover_color="#138496", 
            font=("Roboto", 14, "bold"), width=120, state="disabled"
        )
        self.resume_btn.pack(side="left", padx=10)
        
        # Row Entry Frame
        self.row_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.row_frame.pack(pady=5)
        
        self.row_label = ctk.CTkLabel(self.row_frame, text="เริ่มที่บรรทัด:", font=("Roboto", 14))
        self.row_label.pack(side="left", padx=5)
        
        self.row_entry = ctk.CTkEntry(self.row_frame, font=("Roboto", 14), width=80)
        self.row_entry.insert(0, "2")
        self.row_entry.pack(side="left")
        
        self.start_btn = ctk.CTkButton(
            self.btn_frame, 
            text="▶️ Start Bot", 
            command=self.start_bot, 
            fg_color="#28a745", 
            hover_color="#218838",
            font=("Roboto", 16, "bold"),
            width=150, height=40
        )
        self.start_btn.pack(side="left", padx=10)
        
        self.stop_btn = ctk.CTkButton(
            self.btn_frame, 
            text="⏹️ Stop Bot", 
            command=self.stop_bot, 
            fg_color="#dc3545", 
            hover_color="#c82333",
            font=("Roboto", 16, "bold"),
            width=150, height=40
        )
        self.stop_btn.pack(side="left", padx=10)
        
        # OTP Frame
        self.otp_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.otp_frame.pack(pady=5)
        
        self.otp_entry = ctk.CTkEntry(self.otp_frame, placeholder_text="กรอกรหัส OTP ที่นี่...", font=("Roboto", 14), width=200)
        self.otp_entry.pack(side="left", padx=(0, 10))
        
        self.otp_btn = ctk.CTkButton(self.otp_frame, text="✅ ส่ง OTP", command=self.submit_otp, width=100)
        self.otp_btn.pack(side="left")
        
        # Log Box
        self.log_label = ctk.CTkLabel(self, text="📝 สถานะการทำงาน (Log):", font=("Roboto", 14))
        self.log_label.pack(anchor="w", padx=20)
        
        self.log_box = ctk.CTkTextbox(self, width=660, height=320, font=("Consolas", 12))
        self.log_box.pack(pady=(5, 20), padx=20, fill="both", expand=True)
        
        # Redirect stdout
        sys.stdout = TextRedirector(self.log_box)
        
        print("✅ พร้อมทำงาน! กดปุ่ม 'Start Bot' เพื่อเริ่มดึงข้อมูล")
        print("คำเตือน: ห้ามขยับเมาส์ไปมุมจอขณะที่บอทกำลังคัดลอกข้อมูลจาก Google Sheets")
        
    def pause_bot(self):
        global is_paused
        is_paused = True
        self.pause_btn.configure(state="disabled")
        self.resume_btn.configure(state="normal")
        print("\n[⏸️] พักการทำงานชั่วคราว... (บอทจะหยุดนิ่ง)")
        
    def resume_bot(self):
        global is_paused
        is_paused = False
        self.resume_btn.configure(state="disabled")
        self.pause_btn.configure(state="normal")
        print("\n[▶️] ทำงานต่อ...")
        
    def submit_otp(self):
        global user_submitted_otp
        otp = self.otp_entry.get().strip()
        if otp:
            user_submitted_otp = otp
            self.otp_entry.delete(0, 'end')
            print(f"\n[💬] รับรหัส OTP: {otp} (กำลังนำไปกรอกในหน้าเว็บ...)")
            
    def start_bot(self):
        self.start_btn.configure(state="disabled")
        print("\n===========================================")
        print("🚀 กำลังเริ่มต้นบอท...")
        threading.Thread(target=run_bot_thread, args=(self,), daemon=True).start()
        
    def stop_bot(self):
        global stop_requested
        stop_requested = True
        print("\n⚠️ ได้รับคำสั่งหยุด... บอทจะหยุดทำงานในรอบถัดไป!")
        # Trigger mouse movement to force failsafe if stuck in pyatogui
        try:
            import pyautogui
            pyautogui.moveTo(0, 0) # Force failsafe
        except:
            pass

if __name__ == "__main__":
    app = BotApp()
    app.mainloop()

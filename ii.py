from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
import time
import os
from urllib.parse import urljoin

if not os.path.exists('scraped_data'):
    os.makedirs('scraped_data')

driver = webdriver.Chrome()
wait = WebDriverWait(driver, 5)
all_books = []
thirst_book_url = None
print("Начинаем парсинг 4 страниц...")
for page_num in range(1, 5):  
    print(f"Парсим страницу {page_num}...")
       
    if page_num == 1:
        url = "http://books.toscrape.com/index.html"
    else:
        url = f"http://books.toscrape.com/catalogue/page-{page_num}.html"
    
    driver.get(url)
    time.sleep(1)  
    try:
        books = wait.until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article.product_pod"))
        )
   
        for book in books:
            book_data = {}
            
            try:
                title_elem = book.find_element(By.CSS_SELECTOR, "h3 a")
                title = title_elem.get_attribute("title")
                book_data["title"] = title
           
                if "thirst" in title.lower():
                    thirst_book_url = title_elem.get_attribute("href")
                    if not thirst_book_url.startswith("http"):
                        thirst_book_url = urljoin(url, thirst_book_url)
                        print(f"Найдена книга 'Thirst' на странице {page_num}!")
              
                price_elem = book.find_element(By.CSS_SELECTOR, "p.price_color")
                book_data["price"] = price_elem.text

                availability_elem = book.find_element(By.CSS_SELECTOR, "p.instock.availability")
                book_data["availability"] = availability_elem.text.strip()
                
                all_books.append(book_data)
                
            except Exception as e:
                print(f"Ошибка при парсинге книги: {e}")
                continue     
        print(f"Страница {page_num} обработана. Найдено книг: {len(books)}") 
    except Exception as e:
        print(f"Ошибка при загрузке страницы {page_num}: {e}")
        continue
output_file = 'scraped_data/books_data.json'
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(all_books, f, ensure_ascii=False, indent=4)
print(f"\nПарсинг завершен! Всего собрано {len(all_books)} книг.")
print(f"Данные сохранены в файл: {output_file}")
if thirst_book_url:
    print(f"\nНайдена книга 'Thirst'! Переходим по ссылке: {thirst_book_url}")   
    driver.get(thirst_book_url)
    time.sleep(2)  
    screenshot_path = 'scraped_data/thirst_book_screenshot.png'
    driver.save_screenshot(screenshot_path)   
    print(f"Скриншот сохранен: {screenshot_path}")
else:
  print("\nКнига 'Thirst' не найдена на 4 страницах.")
driver.quit()
print("\nРабота программы завершена.")

print(f"\nСтатистика: {len(all_books)} книг с {page_num} страниц")
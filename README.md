# 📧 Mailing Service - Сервис управления рассылками

## 📋 Описание проекта

Веб-приложение на Django для управления email-рассылками. Позволяет создавать клиентов, сообщения, рассылки, отправлять письма и отслеживать статистику.

### 🎯 Функциональность

- ✅ Регистрация и аутентификация пользователей
- ✅ Подтверждение email
- ✅ CRUD для клиентов (получателей)
- ✅ CRUD для сообщений
- ✅ CRUD для рассылок
- ✅ Динамическое обновление статуса рассылок
- ✅ Отправка писем с сохранением истории попыток
- ✅ Статистика на главной странице
- ✅ Кеширование для повышения производительности
- ✅ Админ-панель для управления

## 🛠 Технологии

| Технология | Версия | Назначение |
|------------|--------|------------|
| Python | 3.8+ | Язык программирования |
| Django | 5.2 | Веб-фреймворк |
| SQLite | - | База данных (разработка) |
| Bootstrap | 5.3 | CSS-фреймворк |

## 📁 Структура

mailing_service/
│
├── 📄 manage.py
├── 📄 requirements.txt
├── 📄 .gitignore
├── 📄 .env.example
├── 📄 README.md
│
├── 📂 config/                             
│   ├── 📄 __init__.py
│   ├── 📄 asgi.py
│   ├── 📄 settings.py
│   ├── 📄 urls.py
│   └── 📄 wsgi.py
│
├── 📂 mailing/                             
│   ├── 📄 __init__.py
│   ├── 📄 admin.py                         
│   ├── 📄 apps.py                         
│   ├── 📄 models.py                       
│   ├── 📄 views.py                         
│   ├── 📄 urls.py                          
│   ├── 📄 forms.py                         
│   ├── 📄 services.py                      
│   ├── 📄 tests.py                        
│   │
│   ├── 📂 fixtures/                        
│   │   ├── 📄 clients.json
│   │   ├── 📄 messages.json
│   │   ├── 📄 mailings.json
│   │   └── 📄 groups.json
│   │
│   ├── 📂 management/                     
│   │   └── 📂 commands/
│   │       ├── 📄 __init__.py
│   │       ├── 📄 create_groups.py         
│   │       ├── 📄 load_test_data.py        
│   │       ├── 📄 test_redis.py           
│   │       └── 📄 create_test_data.py
│   └── 📂 templates/                      
│       └── 📂 mailing/
│           ├── 📄 base.html               
│           ├── 📄 dashboard.html           
│           │
│           ├── 📄 client_list.html        
│           ├── 📄 client_form.html         
│           ├── 📄 client_confirm_delete.html
│           │
│           ├── 📄 message_list.html       
│           ├── 📄 message_form.html        
│           ├── 📄 message_confirm_delete.html
│           │
│           ├── 📄 mailing_list.html        
│           ├── 📄 mailing_form.html     
│           ├── 📄 mailing_detail.html     
│           ├── 📄 mailing_confirm_delete.html 
│           ├── 📄 mailing_send.html        
│           │
│           └── 📂 includes/               
│               ├── 📄 header.html         
│               └── 📄 footer.html          
│
├── 📂 users/                              
│   ├── 📄 __init__.py
│   ├── 📄 admin.py                         
│   ├── 📄 apps.py                          
│   ├── 📄 models.py                       
│   ├── 📄 views.py                         
│   ├── 📄 urls.py                         
│   ├── 📄 forms.py                         
│   ├── 📄 tests.py                         
│   │
│   └── 📂 templates/                       
│       └── 📂 users/
│           ├── 📄 register.html           
│           ├── 📄 login.html               
│           ├── 📄 profile.html             
│           ├── 📄 password_reset.html     
│           └── 📄 password_reset_confirm.html 
│
└── 📂 venv/                                
    ├── 📂 Scripts/                         
    └── 📂 Lib/                            


## 📦 Установка

```bash
# 1. Клонирование
git clone git@github.com:HapkoM01/mailing_service.git
cd mailing_service

# 2. Виртуальное окружение
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux

# 3. Установка зависимостей
pip install -r requirements.txt

# 4. Миграции
python manage.py makemigrations
python manage.py migrate

# 5. Создание суперпользователя
python manage.py createsuperuser

# 6. Создание групп
python manage.py create_groups

# 7. Запуск
python manage.py runserver
```


## 👨‍💻 Код написал:

### 𝑯𝒂𝒑𝒌𝒐𝑴 - 𝑩𝒆𝒈𝒊𝒏𝒏𝒆𝒓 𝑷𝒚𝒕𝒉𝒐𝒏-𝒅𝒆𝒗𝒆𝒍𝒐𝒑𝒆𝒓!

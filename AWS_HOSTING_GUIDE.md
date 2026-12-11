# AWS EC2 deployment

This project is a Django app. The steps below deploy it on one Ubuntu EC2 instance with the existing SQLite database, Nginx, Gunicorn, and local persistent media storage. SQLite is suitable for a small, single-instance deployment; a busy app with many simultaneous writes may eventually need PostgreSQL. Keep the database and uploaded media on the instance's persistent EBS volume and back them up.

## Before launching

- In the EC2 security group, allow SSH (22) only from your current IP address. Allow HTTP (80) and HTTPS (443) from the internet.
- Launch Ubuntu Server 24.04 LTS. An Elastic IP is recommended so the address remains stable.
- This repository currently tracks `db.sqlite3`. Keep the repository private unless you have verified that the database contains no private user data. The steps below copy the current local database and media to the EC2 instance.
- `build.sh` is not a production deploy command: it runs a question script that deletes existing `AIQuestion` rows and a recovery script that sets a known administrator password. Do not run it on the server.

## 1. Install server packages

SSH into the instance, then run:

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip nginx git rsync
```

Clone the repository and install Python dependencies:

```bash
git clone https://github.com/Lohithkumar088/INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM.git
cd INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 2. Prepare persistent app data and production settings

Create a directory for the SQLite database on the EC2 EBS volume and give the app user access:

```bash
mkdir -p /home/ubuntu/quiz-data
chmod 700 /home/ubuntu/quiz-data
```

Generate a Django secret key:

```bash
venv/bin/python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

Create `/etc/quiz-app.env` with the values for your deployment. The service uses the tracked `Intelligent_Quiz.settings` module. Use the EC2 Elastic IP or DNS name for the initial HTTP setup. Once HTTPS is configured, change the origins to `https://`, enable the secure cookies, and set `SECURE_SSL_REDIRECT=True`.

```ini
DJANGO_SETTINGS_MODULE=Intelligent_Quiz.settings
DEBUG=False
SECRET_KEY=PASTE_THE_GENERATED_SECRET_HERE
ALLOWED_HOSTS=YOUR_EC2_ELASTIC_IP
CSRF_TRUSTED_ORIGINS=http://YOUR_EC2_ELASTIC_IP
SQLITE_PATH=/home/ubuntu/quiz-data/db.sqlite3
SECURE_SSL_REDIRECT=False
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
SECURE_HSTS_SECONDS=3600
USE_X_FORWARDED_PROTO=True
OPENAI_API_KEY=
```

Lock down the environment file:

```bash
sudo chown root:ubuntu /etc/quiz-app.env
sudo chmod 640 /etc/quiz-app.env
```

## 3. Copy your current database and uploaded avatars

Run these commands from your Mac's Terminal, in the project directory. Replace the key path and public IP. Keep the app stopped while copying so SQLite is consistent. The copy goes to the instance's persistent disk, not the Git checkout.

```bash
scp -i "/path/to/quiz-key.pem" db.sqlite3 ubuntu@YOUR_EC2_PUBLIC_IP:/home/ubuntu/quiz-data/db.sqlite3
rsync -a -e 'ssh -i /path/to/quiz-key.pem' media/ ubuntu@YOUR_EC2_PUBLIC_IP:/home/ubuntu/INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM/media/
```

If you have no data you want to keep, skip the copy and let migrations create a fresh database. Copying `media/` preserves uploaded profile avatars referenced by the database.

## 4. Migrate and collect static files

```bash
sudo -u ubuntu bash -lc 'cd /home/ubuntu/INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM && set -a && source /etc/quiz-app.env && set +a && ./venv/bin/python manage.py migrate && ./venv/bin/python manage.py collectstatic --noinput'
```

If your copied database does not already have an administrator, create one interactively:

```bash
sudo -u ubuntu bash -lc 'cd /home/ubuntu/INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM && set -a && source /etc/quiz-app.env && set +a && ./venv/bin/python manage.py createsuperuser'
```

Do not run the bundled seed/recovery scripts blindly; they are not safe to repeat on a live database.

## 5. Run Gunicorn with systemd

Create `/etc/systemd/system/quiz-app.service`:

```ini
[Unit]
Description=Intelligent Quiz Django application
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM
EnvironmentFile=/etc/quiz-app.env
ExecStart=/home/ubuntu/INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:8000 Intelligent_Quiz.wsgi:application
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Then start it:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now quiz-app
sudo systemctl status quiz-app
```

## 6. Configure Nginx

Create `/etc/nginx/sites-available/quiz-app` and replace `YOUR_EC2_ELASTIC_IP` with the address used in the environment file:

```nginx
server {
    listen 80;
    server_name YOUR_EC2_ELASTIC_IP;

    location /static/ {
        alias /home/ubuntu/INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM/staticfiles/;
    }

    location /media/ {
        alias /home/ubuntu/INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM/media/;
    }

    location / {
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass http://127.0.0.1:8000;
    }
}
```

Enable and reload the site:

```bash
sudo ln -s /etc/nginx/sites-available/quiz-app /etc/nginx/sites-enabled/quiz-app
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl reload nginx
```

The site should now load at `http://YOUR_EC2_ELASTIC_IP`.

## 7. Enable HTTPS for a domain

Point a domain's DNS A record at the Elastic IP. Then install Certbot and obtain a certificate:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d YOUR_DOMAIN
```

Update `/etc/quiz-app.env` to use `ALLOWED_HOSTS=YOUR_DOMAIN,www.YOUR_DOMAIN`, `CSRF_TRUSTED_ORIGINS=https://YOUR_DOMAIN,https://www.YOUR_DOMAIN`, `SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`, and `CSRF_COOKIE_SECURE=True`, then restart the app:

```bash
sudo systemctl restart quiz-app
```

## Updating the app

After pushing a reviewed change, SSH into the instance and run:

```bash
cd /home/ubuntu/INTELLIGENT-QUIZ-MANAGEMENT-SYSTEM
git pull --ff-only
source venv/bin/activate
pip install -r requirements.txt
set -a && source /etc/quiz-app.env && set +a
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart quiz-app
```

Back up `/home/ubuntu/quiz-data/db.sqlite3` and the `media/` directory to storage outside the instance. Do not use the repository's `build.sh` for updates.

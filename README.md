
# KutyApp – Kutyasétáltatási időpontfoglaló rendszer

## A projekt bemutatása

A KutyApp egy konténerizált webalkalmazás, amely
kutyasétáltatási időpontok foglalását és kezelését
teszi lehetővé.

A projekt célja a Docker Swarm működésének,
az elosztott rendszerek alapelveinek, a horizontális
skálázásnak, a terheléselosztásnak és az automatikus
hibahelyreállításnak a gyakorlati bemutatása.

## Felhasznált technológiák

- Frontend: HTML, CSS, JavaScript
- Backend: Python, Flask, Gunicorn
- Adatbázis: PostgreSQL
- Webszerver és reverse proxy: Nginx
- Konténerizáció: Docker
- Konténer-orchesztráció: Docker Swarm
- Image-tárolás: Docker Hub
- Hálózat: Docker Overlay Network
- Jelszókezelés: Docker Secrets
- Külső elérhetőség: Cloudflare Tunnel

## Az alkalmazás funkciói

- Kutyasétáltatási időpont foglalása
- Foglalások listázása
- Foglalások törlése
- Dupla foglalások megakadályozása
- Backend állapotának ellenőrzése

## A projekt felépítése

    KutyApp/
    ├── backend/
    │   ├── app.py
    │   ├── Dockerfile
    │   └── requirements.txt
    ├── frontend/
    │   ├── index.html
    │   ├── style.css
    │   ├── script.js
    │   ├── nginx.conf
    │   └── Dockerfile
    ├── stack.yml
    ├── README.md
    └── .gitignore

## Telepítés és indítás

### 1. Előfeltételek

- Docker Desktop vagy Docker Engine
- Működő Docker Swarm környezet
- Internetkapcsolat az image-ek letöltéséhez

### 2. Docker Swarm inicializálása

    docker swarm init

Ez a lépés kihagyható, ha a Swarm már aktív.

### 3. Adatbázisjelszó létrehozása

PowerShell használatával:

    Read-Host "Adatbazis jelszava" -MaskInput | docker secret create db_password -

A parancshoz PowerShell 7.2 vagy újabb verzió szükséges.
Már létező secret esetén ez a lépés kihagyható.

### 4. Stack telepítése

    docker stack deploy -c stack.yml kutyapp

### 5. Szolgáltatások ellenőrzése

    docker stack services kutyapp

### 6. Az alkalmazás megnyitása

    http://localhost:8080

## Horizontális skálázás

A backend példányainak száma dinamikusan növelhető:

    docker service scale kutyapp_backend=4

## Terheléselosztás tesztelése

PowerShell használatával:

    1..10 | ForEach-Object { Invoke-RestMethod http://localhost:8080/api/health }

A válaszok tartalmazzák a kiszolgáló konténer
azonosítóját és állapotát.

## Hibatűrés

Egy backend konténer váratlan leállítása esetén
a Docker Swarm automatikusan új példányt hoz létre.

A teszt során a leállított konténer helyett új
konténer jött létre, és mind a négy backend
példány healthy állapotban válaszolt.

## Perzisztens adattárolás

A PostgreSQL adatbázis Docker volume-ot használ,
így a foglalások a konténer újralétrehozása után
is megmaradhatnak.

## Külső elérhetőség

Az alkalmazás Cloudflare Quick Tunnel segítségével
az interneten keresztül is elérhető.

    docker run --rm --name kutyapp-tunnel cloudflare/cloudflared:latest tunnel --no-autoupdate --url http://host.docker.internal:8080

A generált publikus URL ideiglenes, és a tunnel
folyamatos működéséhez kötött.

Az alkalmazás oktatási célú prototípus,
felhasználói hitelesítés nélkül.

## A stack leállítása

    docker stack rm kutyapp

## Készítette

Fehér-Sallai Klaudia
Óbudai Egyetem
2026

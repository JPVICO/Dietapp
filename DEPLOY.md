# Guía de deploy — Railway + Vercel

Total: ~15 minutos si nunca usaste ninguno de los dos. Si ya tenés cuenta y CLI configurado, ~5 minutos.

```
┌───────────────────────┐         ┌────────────────────────────┐
│   1. GitHub           │         │   2. Railway               │
│   pushear el repo     │ ──────► │   - Postgres (1 click)     │
│                       │         │   - Backend (Dockerfile)   │
└───────────────────────┘         └──────────┬─────────────────┘
                                             │ URL pública
                                             ▼
                                  ┌────────────────────────────┐
                                  │   3. Vercel                │
                                  │   - Frontend (folder=frontend) │
                                  │   - NEXT_PUBLIC_API_URL    │
                                  └────────────────────────────┘
```

---

## Paso 1 · Subir el código a GitHub

Desde la carpeta del repo (`nutricion-app/`):

```bash
gh repo create nutricion-app --private --source=. --push
```

Si no tenés `gh` instalado, alternativa:

```bash
# Creá un repo vacío en https://github.com/new (privado, sin README)
git remote add origin git@github.com:TU_USUARIO/nutricion-app.git
git branch -M main
git push -u origin main
```

---

## Paso 2 · Desplegar el backend en Railway

### 2.1 — Crear el proyecto

1. Andá a https://railway.app/new
2. **Deploy from GitHub repo** → seleccioná `nutricion-app`
3. Cuando te pregunte **root directory**, poné: `backend`
4. Railway detecta el `Dockerfile` y empieza a buildear. Esperá ~2 min.

### 2.2 — Agregar Postgres

Mientras buildea, en el mismo proyecto:

1. Click **+ New** → **Database** → **PostgreSQL**
2. Railway crea la DB y la conecta automáticamente — inyecta `DATABASE_URL` en el servicio backend.

### 2.3 — Variables de entorno del backend

En el servicio del backend, tab **Variables**:

| Variable | Valor |
|---|---|
| `DATABASE_URL` | (ya viene de Postgres — no tocar) |
| `CORS_ORIGINS` | *(lo seteamos en el paso 3, cuando sepamos la URL de Vercel)* |
| `AUTO_SEED` | `true` |
| `ENVIRONMENT` | `production` |

**Nota técnica resuelta:** Railway inyecta `DATABASE_URL` con prefijo `postgresql://` y nuestro driver (psycopg v3) necesita `postgresql+psycopg://`. El código en `app/config.py` lo **normaliza automáticamente** — no tenés que hacer nada.

### 2.4 — Generar el dominio público

En el servicio backend → **Settings** → **Networking** → **Generate Domain**.
Te queda algo como `nutricion-api-production.up.railway.app`.

**Probá** en el navegador: `https://nutricion-api-production.up.railway.app/health` → debe responder `{"status":"ok"}`.

Y `https://.../api/foods` → debe devolver 99 alimentos.

---

## Paso 3 · Desplegar el frontend en Vercel

### 3.1 — Importar el repo

1. Andá a https://vercel.com/new
2. **Import Git Repository** → seleccioná `nutricion-app`
3. **Root directory** → click en *Edit* → seleccioná `frontend`
4. **Framework Preset** → Next.js *(autodetectado)*
5. NO le des deploy todavía — primero agregá la variable de entorno:

### 3.2 — Variable de entorno

En la sección **Environment Variables**:

| Variable | Valor |
|---|---|
| `NEXT_PUBLIC_API_URL` | `https://nutricion-api-production.up.railway.app` *(la URL del paso 2.4)* |

### 3.3 — Deploy

Click **Deploy**. Esperá ~1.5 min.
Te queda una URL tipo `https://nutricion-app-TU_USUARIO.vercel.app`.

---

## Paso 4 · Conectar el frontend con el backend (CORS)

Ahora que tenés la URL de Vercel, volvé a **Railway → backend → Variables**:

| Variable | Valor |
|---|---|
| `CORS_ORIGINS` | `https://nutricion-app-TU_USUARIO.vercel.app` |

Railway hace **redeploy automático** del backend. Esperá 30 segundos.

---

## Paso 5 · Probar

Abrí la URL de Vercel en el navegador. Deberías ver:

- **Inicio** con macros del día (hoy es martes → Menú B)
- **Menús A / B** editable
- **Semana** con las 7 filas
- **Lista de compras** auto-armada
- **Alimentos** con los 99 ítems argentinos
- **Perfil** con tus targets

Si algo no carga, abrí DevTools → Network → mirá si las llamadas a `/api/*` están dando 200. Errores comunes más abajo.

---

## Troubleshooting

### "Failed to fetch" en el frontend
- ¿La URL del backend en `NEXT_PUBLIC_API_URL` empieza con `https://` y no termina en `/`?
- ¿`CORS_ORIGINS` en Railway tiene la URL exacta de Vercel? (sensible a `https` vs `http`, sin barra final)
- Mirá los logs del backend en Railway → tab **Deployments → View logs**

### "psycopg.OperationalError"
La conexión a Postgres falla. Probá:
1. En Railway, copiá el valor de `DATABASE_URL` desde la tab **Connect** del servicio Postgres
2. Reemplazá el prefijo `postgresql://` por `postgresql+psycopg://`
3. Sobrescribí la variable en el servicio backend con el valor manual

### El backend tira `relation "profile" does not exist`
El `AUTO_SEED=true` no se ejecutó. En Railway → backend → **Settings → Restart**. Mirá los logs: en el primer arranque debería decir "Tables created, seeding…".

### Después del primer deploy
- Cambiá `AUTO_SEED` a `false` en Railway para que no intente re-seedear en cada redeploy. Es idempotente (chequea antes), pero es buena higiene.

---

## Re-deploys posteriores

Cualquier `git push` a `main` dispara redeploys automáticos en ambos servicios. Si cambiás solo el frontend, solo redeploya Vercel. Si tocás solo el backend, solo redeploya Railway.

Para migraciones de schema más adelante:

```bash
cd backend
alembic revision --autogenerate -m "add foo column"
git add alembic/versions/* && git commit -m "migration: add foo"
git push
```

Railway corre `alembic upgrade head` automáticamente si lo agregás al `CMD` del Dockerfile (te lo armo cuando lo necesitemos).

---

## Costo esperado

- **Vercel hobby**: gratis para uso personal — pasás a Pro ($20/mes) solo si necesitás dominio comercial.
- **Railway**: $5 de crédito gratis al mes. La app idle consume ~$2-3/mes. Si la dejás corriendo 24/7 con tráfico mínimo, vas a quemar el crédito free y pasar al plan Hobby ($5/mes).

Total estimado: **$0 al principio, $5/mes después del primer mes** si no apagás Railway.

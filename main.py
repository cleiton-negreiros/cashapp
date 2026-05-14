from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import FileResponse
import csv
import os

app = FastAPI(title="CashApp")

BASE_DIR = os.path.dirname(__file__)
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

CSV_PATH = os.path.join(BASE_DIR, "data", "finances.csv")

HEADER_LABELS = {
    "FIXA", "EXTRA", "BALANÇO", "SALDO INICIAL", "MATRIZ DA MACRO",
    "SALDO FINAL", "CUSTO VIDA", "DESPESA EX", "INVESTIDO", "Real:",
    "Ideal", "Meta R$", "FIXO", "GERAL", "REAL", "ABSOLUTO", "ENTRADA",
    "SAÍDA", "TOTAL RECEITAS", "TOTAL DESPESAS", "TOTAL RENDI/OS",
    "SALDO ANTERIOR", "TIPO", "VALOR/MÊS", "PERCENTUAL",
}

VALUE_COLS = [4, 6, 8, 11, 13, 15]

def parse_brl(value: str) -> float:
    if not value or value.strip() in ("", "-"):
        return 0.0
    value = value.strip().replace('"', '').replace('R$', '').replace(' ', '')
    if not value:
        return 0.0
    negative = value.startswith('-')
    if negative:
        value = value[1:]
    value = value.replace('.', '').replace(',', '.')
    try:
        result = float(value)
        return -result if negative else result
    except ValueError:
        return 0.0

def load_transactions():
    transactions = []
    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or len(row) < 4:
                continue
            date_str = row[0].strip()
            desc = row[1].strip()
            tipo = row[2].strip()
            categoria = row[3].strip()

            if not date_str or not desc:
                continue
            if not any(c.isdigit() for c in date_str):
                continue
            if date_str in HEADER_LABELS or desc in HEADER_LABELS or tipo in HEADER_LABELS:
                continue

            valor = 0.0
            for i in VALUE_COLS:
                if i < len(row):
                    cell = row[i].strip()
                    if cell and cell not in ("", "-") and any(c.isdigit() for c in cell):
                        parsed = parse_brl(cell)
                        if parsed != 0:
                            valor = parsed
                            break

            transactions.append({
                "date": date_str,
                "description": desc,
                "type": tipo if tipo and tipo != "-" else categoria,
                "category": categoria,
                "value": valor,
            })
    return transactions

def get_summary(transactions):
    categories = {}
    types = {}
    monthly = {}
    total_receitas = 0
    total_despesas = 0

    for t in transactions:
        cat = t["category"]
        tipo = t["type"]
        valor = t["value"]

        categories[cat] = categories.get(cat, 0) + valor
        types[tipo] = types.get(tipo, 0) + valor

        month = t["date"]
        if "-" in month:
            parts = month.split("-")
            month_key = parts[-1] if len(parts) > 1 else month
        else:
            month_key = month
        monthly[month_key] = monthly.get(month_key, 0) + valor

        if valor > 0:
            total_receitas += valor
        else:
            total_despesas += valor

    return {
        "categories": dict(sorted(categories.items(), key=lambda x: abs(x[1]), reverse=True)),
        "types": types,
        "monthly": monthly,
        "total_receitas": total_receitas,
        "total_despesas": total_despesas,
        "saldo": total_receitas + total_despesas,
    }

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    transactions = load_transactions()
    summary = get_summary(transactions)
    return templates.TemplateResponse("index.html", {
        "request": request,
        "transactions": transactions,
        "summary": summary,
    })

@app.get("/transactions", response_class=HTMLResponse)
async def transactions_page(request: Request):
    transactions = load_transactions()
    return templates.TemplateResponse("transactions.html", {
        "request": request,
        "transactions": transactions,
    })

@app.get("/api/data")
async def api_data():
    transactions = load_transactions()
    summary = get_summary(transactions)
    return JSONResponse({
        "transactions": transactions,
        "summary": summary,
    })

@app.get("/manifest.json")
async def manifest():
    return JSONResponse({
        "name": "CashApp",
        "short_name": "CashApp",
        "description": "Controle de finanças pessoais",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0f172a",
        "theme_color": "#0f172a",
        "icons": [
            {"src": "/static/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/static/icons/icon-512.png", "sizes": "512x512", "type": "image/png"}
        ]
    })

@app.get("/sw.js")
async def service_worker():
    return FileResponse(os.path.join(BASE_DIR, "static", "sw.js"), media_type="application/javascript")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

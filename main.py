from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
import psycopg2

app = FastAPI()

# Kết nối Cloud DB (Neon.tech/Supabase)
DATABASE_URL = "postgresql://neondb_owner:npg_oA1IfiZX6SUJ@ep-dry-paper-amh53gj4-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

def get_product_data(code):
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    cur.execute("SELECT product_name, product_of, farm, website, energy, expired_date FROM agricultural_products WHERE product_code = %s", (code,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row

@app.get("/display/{product_code}", response_class=HTMLResponse)
async def display_product(product_code: str):
    data = get_product_data(product_code)
    if not data:
        return "<h1>Product Not Found!</h1>"

    # Giao diện HTML siêu đẹp cho điện thoại
    html_content = f"""
    <html>
        <head>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{ font-family: sans-serif; background: #f0f2f5; display: flex; justify-content: center; padding: 20px; }}
                .card {{ background: white; padding: 20px; border-radius: 15px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); width: 100%; max-width: 400px; }}
                h2 {{ color: #2ecc71; text-align: center; }}
                .info {{ border-bottom: 1px solid #eee; padding: 10px 0; }}
                .label {{ color: gray; font-size: 12px; }}
                .value {{ font-size: 16px; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="card">
                <h2>{data[0]}</h2>
                <div class="info"><div class="label">Origin</div><div class="value">{data[1]}</div></div>
                <div class="info"><div class="label">Farm</div><div class="value">{data[2]}</div></div>
                <div class="info"><div class="label">Energy</div><div class="value">{data[4]}</div></div>
                <div class="info"><div class="label">Expiry</div><div class="value">{data[5]}</div></div>
                <br>
                <center><a href="{data[3]}" style="color: blue;">Visit Website</a></center>
            </div>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content)
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
import psycopg2

app = FastAPI()

# Kết nối Cloud DB (Neon.tech/Supabase)
DATABASE_URL = "postgresql://neondb_owner:npg_oA1IfiZX6SUJ@ep-dry-paper-amh53gj4-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

def get_product_data(code):
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    # Thêm image_url vào câu lệnh SELECT
    cur.execute("SELECT product_name, product_of, farm, website, energy, expired_date, image_url FROM agricultural_products WHERE product_code = %s", (code,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row

@app.get("/display/{product_code}", response_class=HTMLResponse)
async def display_product(product_code: str):
    data = get_product_data(product_code)
    if not data:
        return "<h1>Product Not Found!</h1>"

    # Lấy link ảnh, nếu không có thì dùng ảnh mặc định
    img_src = data[6] if data[6] else "https://via.placeholder.com/400x250?text=No+Image"

    html_content = f"""
    <html>
        <head>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f0f2f5; display: flex; justify-content: center; padding: 20px; margin: 0; }}
                .card {{ background: white; border-radius: 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.1); width: 100%; max-width: 400px; overflow: hidden; }}
                .product-img {{ width: 100%; height: 200px; object-fit: cover; }}
                .content {{ padding: 20px; }}
                h2 {{ color: #2ecc71; margin-top: 0; text-align: center; font-size: 24px; }}
                .info {{ border-bottom: 1px solid #f0f0f0; padding: 12px 0; display: flex; justify-content: space-between; }}
                .label {{ color: #7f8c8d; font-size: 13px; font-weight: 600; text-transform: uppercase; }}
                .value {{ font-size: 15px; font-weight: 500; color: #2c3e50; }}
                .footer {{ text-align: center; padding: 20px; background: #fafafa; }}
                .btn {{ background: #2ecc71; color: white; text-decoration: none; padding: 10px 20px; border-radius: 25px; font-weight: bold; font-size: 14px; }}
            </style>
        </head>
        <body>
            <div class="card">
                <img src="{img_src}" class="product-img" alt="Product Image">
                <div class="content">
                    <h2>{data[0]}</h2>
                    <div class="info"><div class="label">Origin</div><div class="value">{data[1]}</div></div>
                    <div class="info"><div class="label">Farm</div><div class="value">{data[2]}</div></div>
                    <div class="info"><div class="label">Energy</div><div class="value">{data[4]}</div></div>
                    <div class="info"><div class="label">Expiry</div><div class="value">{data[5]}</div></div>
                </div>
                <div class="footer">
                    <a href="{data[3]}" class="btn">VISIT WEBSITE</a>
                </div>
            </div>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content)
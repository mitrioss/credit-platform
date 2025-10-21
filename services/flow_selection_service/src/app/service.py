from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api.v1.routers.product import product_router

app = FastAPI(
    title='Flow selection service',
)

@app.get('/')
async def home_page() -> RedirectResponse:
    return RedirectResponse(url='/docs')


app.include_router(product_router)

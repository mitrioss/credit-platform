from fastapi import FastAPI

from app.api.v1.routes.product import product_router

app = FastAPI(
    title='Flow selection service',
)


@app.get('/')
async def home_page() -> dict[str, str]:
    return {'message': 'flow-serice'}


app.include_router(product_router)

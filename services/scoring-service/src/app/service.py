from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api.v1.routers.scoring_router import scoring_router

app = FastAPI(
    title='Scoring service',
)


@app.get('/')
async def home_page() -> RedirectResponse:
    return RedirectResponse(url='/docs')


app.include_router(scoring_router)

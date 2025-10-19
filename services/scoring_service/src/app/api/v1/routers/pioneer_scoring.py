from fastapi import APIRouter

from app.api.v1.schemas.decision import DecisionResponse, DecisionType
from app.api.v1.schemas.user import UserRequest
from app.data_sources.user_repository import user_repository
from app.services.scoring import score_pioneer

scoring_router = APIRouter(tags=['Скоринг клиента'], prefix='/api/v1/scoring')


@scoring_router.post(
    '/pioneer',
    response_model=DecisionResponse,
    summary='Скоринг нового клиента',
    description='Принимает данные пользователя и список продуктов. '
    'Возвращает решение (accepted/rejected) и подходящий продукт.',
)
def pioneer_scoring(request: UserRequest) -> DecisionResponse:
    user_product = score_pioneer(request.user, request.products)
    if user_product:
        user_repository.add_user(request.user)
        return DecisionResponse(decision=DecisionType.accepted, product=user_product)
    return DecisionResponse(decision=DecisionType.rejected)

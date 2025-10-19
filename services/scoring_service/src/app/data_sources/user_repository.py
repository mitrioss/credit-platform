from app.api.v1.schemas.user import User


class UserRepository:
    def __init__(self) -> None:
        self.data_user: dict[int, User] = {}
        self.next_id: int = 1

    def get_user_by_id(self, id: int) -> User | None:
        return self.data_user.get(id)

    def add_user(self, user: User) -> None:
        user_id = self.next_id
        self.data_user[user_id] = user
        self.next_id += 1


user_repository = UserRepository()

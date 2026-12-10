from datetime import datetime, timezone


class InMemoryStorage:
    """Сховище сутностей User, Category та Record в оперативній пам'яті."""

    def __init__(self) -> None:
        self.users: dict[int, dict] = {}
        self.categories: dict[int, dict] = {}
        self.records: dict[int, dict] = {}
        self._user_seq = 1
        self._category_seq = 1
        self._record_seq = 1

    # --- Users ---
    def list_users(self) -> list[dict]:
        return list(self.users.values())

    def get_user(self, user_id: int) -> dict | None:
        return self.users.get(user_id)

    def create_user(self, name: str) -> dict:
        user = {"id": self._user_seq, "name": name}
        self.users[self._user_seq] = user
        self._user_seq += 1
        return user

    def delete_user(self, user_id: int) -> bool:
        return self.users.pop(user_id, None) is not None

    # --- Categories ---
    def list_categories(self) -> list[dict]:
        return list(self.categories.values())

    def get_category(self, category_id: int) -> dict | None:
        return self.categories.get(category_id)

    def create_category(self, name: str) -> dict:
        category = {"id": self._category_seq, "name": name}
        self.categories[self._category_seq] = category
        self._category_seq += 1
        return category

    def delete_category(self, category_id: int) -> bool:
        return self.categories.pop(category_id, None) is not None

    # --- Records ---
    def get_record(self, record_id: int) -> dict | None:
        return self.records.get(record_id)

    def create_record(
        self,
        user_id: int,
        category_id: int,
        amount: float,
        created_at: str | None = None,
    ) -> dict:
        record = {
            "id": self._record_seq,
            "user_id": user_id,
            "category_id": category_id,
            "created_at": created_at or datetime.now(timezone.utc).isoformat(),
            "amount": amount,
        }
        self.records[self._record_seq] = record
        self._record_seq += 1
        return record

    def delete_record(self, record_id: int) -> bool:
        return self.records.pop(record_id, None) is not None

    def filter_records(
        self,
        user_id: int | None = None,
        category_id: int | None = None,
    ) -> list[dict]:
        result = list(self.records.values())
        if user_id is not None:
            result = [r for r in result if r["user_id"] == user_id]
        if category_id is not None:
            result = [r for r in result if r["category_id"] == category_id]
        return result


db = InMemoryStorage()

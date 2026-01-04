import deal

from config.settings import settings
from domain.shared.exceptions import NotAuthenticatedException
from domain.user.model import User
from infra.clients.auth import AuthClient
from infra.utils import ObjectMapper


class UserAuthenticator:
    """
    Сервис для аутентификации пользователей по токену доступа.

    Использует:
        - AuthClient: для получения информации о пользователе по токену.
        - ObjectMapper: для преобразования сырых данных в доменные
        модели.

    Атрибуты:
        _auth_client (AuthClient): клиент для работы с системой 
        аутентификации.
        _object_mapper (ObjectMapper): маппер для преобразования данных 
        в доменные объекты.
    """

    # Слоты для экономии памяти
    __slots__ = ("_auth_client", "_object_mapper")

    def __init__(
        self,
        object_mapper: ObjectMapper,
        auth_client: AuthClient,
    ) -> None:
        """
        Инициализация UserAuthenticator.

        Args:
            object_mapper (ObjectMapper): Сервис для маппинга сырых 
            данных в доменные объекты.
            auth_client (AuthClient): Клиент для получения данных 
            пользователя по access_token.

        """
        # Клиент для аутентификации пользователя
        self._auth_client: AuthClient = auth_client
        # Маппер обьектов
        self._object_mapper: ObjectMapper = object_mapper

    @deal.raises(
        NotAuthenticatedException,
    )
    async def authenticate(
        self,
        access_token: str,
    ) -> User:
        """
        Аутентифицирует пользователя по токену доступа.

        Последовательность действий:
        1. Проверяет наличие токена. Если токен отсутствует — 
        выбрасывает NotAuthenticatedException.
        2. Запрашивает данные пользователя у AuthClient по переданному 
        токену.
        3. Если данные пользователя не получены (например, токен 
        недействителен или истёк) — выбрасывает 
        NotAuthenticatedException.
        4. Маппит полученные данные в доменную модель User через 
        ObjectMapper.
        5. Возвращает объект User.

        Args:
            access_token (str): Токен доступа для аутентификации 
            пользователя.

        Returns:
            User: Доменный объект пользователя, полученный по токену.

        Raises:
            NotAuthenticatedException: Если токен отсутствует или 
            недействителен.

        """
        # Если нет токена - прокидываем доменную ошибку
        if not access_token:
            raise NotAuthenticatedException()
        # Получаем текущего пользователя по токену
        data: dict[str, str] = await self._auth_client.get(access_token)
        # Если не получены данные пользователя
        # - считаем что у токена истек токен
        if not data:
            raise NotAuthenticatedException()
        # Мапим формат данных из авторизации в формат,
        # подходящий сервису
        if not settings.MODE == "TEST":
            data = self._map_user_data_to_service(data)
        # Маппим данные пользователя в доменную модель
        user: User = self._object_mapper.map_from_raw(data, User)
        # Возвращаем пользователя
        return user
    
    def _map_user_data_to_service(
        self, 
        data: dict[str, str],
    ) -> dict[str, str]:
        """
        Преобразует данные пользователя из формата auth-сервиса
        в формат, используемый внутри приложения.

        Метод выполняет адаптацию структуры и наименований полей,
        возвращаемых внешним сервисом аутентификации, к контракту
        доменной модели `User`.

        Ожидаемый входной формат (auth-сервис):
            {
                "id": str,
                "username": str,
                "roles": list[str], # например: ["ROLE_ADMINISTRATOR"]
                "firstName": str,
                "lastName": str,
                "accessLevel": int
            }

        Возвращаемый формат (внутренний сервис):
            {
                "id": str,
                "email": str,
                "role": str,           # например: "administrator"
                "name": str,           # "FirstName LastName"
                "access_level": int
            }

        Args:
            data (dict[str, str]): Сырые данные пользователя,
            полученные от сервиса аутентификации.

        Returns:
            dict[str, str]: Преобразованные данные пользователя,
            готовые для маппинга в доменную модель `User`.
        """
        service_data = {
            "id": data["id"],
            "email": data["username"],
            "role": data["roles"][0].split('_')[1].lower(),
            "name": data["firstName"] + " " + data["lastName"],
            "access_level": data["accessLevel"],
        }
        return service_data
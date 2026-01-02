import deal

from domain.user.model import User
from domain.shared.exceptions import NotAuthenticatedException
from infra.utils import ObjectMapper
from infra.clients.auth import AuthClient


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
        # Маппим данные пользователя в доменную модель
        user: User = self._object_mapper.map_from_raw(data, User)
        # Возвращаем пользователя
        return user

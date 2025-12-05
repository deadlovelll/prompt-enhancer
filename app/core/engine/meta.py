import importlib
from pathlib import Path
from typing import Tuple, Any, Dict, Type

from fastapi import FastAPI
from starlette.routing import BaseRoute

from api.routers.base.router import BaseRouter
from core.utils.privacy.privatemethod import privatemethod


class AppMeta(type):
    
    '''
    Метакласс для автоматической регистрации роутеров FastAPI и 
    управления порядком маршрутов.

    Этот метакласс используется для автоматизации работы с приложением 
    FastAPI на этапе создания класса, который его содержит. 
    
    Основные задачи:

    1. Автоматическая регистрация роутеров:
       - Находит все роутеры в папке `api/routers` и всех её подпапках.
       - Каждый роутер должен лежать в отдельной папке с файлом 
       `router.py`.
       - Классы роутеров должны наследовать `BaseRouter`.
       - Для каждого найденного роутера формируется URL-префикс на 
       основе структуры
         директорий.
       - Роутеры инстанцируются и добавляются в приложение FastAPI через
       `include_router`.

    2. Сортировка маршрутов:
       - После регистрации всех роутеров маршруты сортируются так, чтобы
       статические пути имели приоритет над динамическими.
       - Это предотвращает конфликт, когда FastAPI может ошибочно 
       трактовать часть статического пути как динамический сегмент 
       (например, `{id}`).

    3. Рекурсивный поиск:
       - Если роутер содержит подпапки с собственными роутерами, 
       они также регистрируются автоматически.
       - Позволяет строить многоуровневую структуру URL без ручной 
       регистрации каждого роутера.

    Применение:
        Класс с этим метаклассом должен содержать атрибут `app`, 
        который является экземпляром `FastAPI`.

    Пример структуры проекта:
        app/
            api/
                routers/
                    users/
                        router.py  -> UsersRouter(BaseRouter)
                        admin/
                            router.py -> AdminRouter(BaseRouter)
                    appeals/
                        router.py -> AppealsRouter(BaseRouter)

    После создания класса:
        - `/users` будет обрабатываться UsersRouter
        - `/users/admin` будет обрабатываться AdminRouter
        - `/appeals` будет обрабатываться AppealsRouter
        - Все маршруты будут отсортированы, чтобы приоритет имели 
        статические пути.

    Примечания:
        - Классметоды в данном метаклассе допустимы, так как весь 
        функционал связан с метапрограммированием и инициализацией 
        класса на этапе его создания.
        - Исключения выбрасываются, если найденный модуль с роутером не 
        содержит корректного класса роутера.
    '''
    
    def __new__(
        cls, 
        name: str, 
        bases: Tuple[Type, ...], 
        namespace: Dict[str, Any],
    ) -> Type:
        
        '''
        Создает новый класс с метаклассом AppMeta.

        На этапе создания класса:
        1. Получает экземпляр FastAPI из атрибута `app` нового класса.
        2. Рекурсивно находит все роутеры в папке `api/routers` и 
        их подпапках.
        3. Инстанцирует каждый роутер и регистрирует его в приложении 
        FastAPI с корректным префиксом.
        4. Сортирует маршруты так, чтобы статические пути имели 
        приоритет над динамическими.

        Args:
            name (str): имя создаваемого класса.
            bases (Tuple[Type, ...]): базовые классы.
            namespace (Dict[str, Any]): словарь атрибутов класса.

        Returns:
            Type: созданный класс.
        '''
        
        new_cls = super().__new__(cls, name, bases, namespace)

        app = getattr(new_cls, 'app', None)

        router_classes = cls._create_router_classes()
        for prefix, router_cls in router_classes.items():
            instance = router_cls()
            app.include_router(instance.router, prefix=prefix)
            
        cls._reorder_routes_on_startup(app)

        return new_cls

    @classmethod
    def _create_router_classes(
        cls, 
        base_path: Path = None, 
        prefix_parts = None,
    ) -> Dict[str, Type]:
        
        '''
        Рекурсивно находит и возвращает все классы роутеров в проекте.

        Каждый роутер должен лежать в отдельной папке с файлом 
        `router.py` и наследовать `BaseRouter`.
        Функция формирует словарь, где ключ — URL-префикс маршрута, 
        а значение — класс роутера.

        Алгоритм работы:

        1. Определяем базовую директорию для поиска роутеров:
        - Если `base_path` не передан, по умолчанию используется 
        `<project_root>/api/routers`.
        2. `prefix_parts` хранит сегменты URL, формируемые по структуре 
        папок:
        - Например, для папки `api/routers/users/admin/router.py` это 
        будет `['users', 'admin']`.
        3. Создаем пустой словарь `classes`, куда будем складывать 
        найденные роутеры.
        4. Проходим по всем элементам текущей директории:
        - Игнорируем файлы и директорию `base` 
        (это служебная папка с родительским классом для роутеров).
        - Если есть файл `router.py`, считаем, что папка содержит роутер.
        5. Для каждой найденной папки с роутером:
        a) Формируем путь модуля для импорта через `importlib` 
        (например, `api.routers.users.router`).
        b) Импортируем модуль.
        c) Ищем в модуле класс, который:
            - Является типом (`isinstance(attr, type)`),
            - Наследует `BaseRouter`,
            - Не является самим `BaseRouter`.
        d) Если такой класс не найден — выбрасываем `RuntimeError`.
        e) Формируем префикс URL для FastAPI:
            - Берем сегменты `prefix_parts + [entry.name]`.
            - Склеиваем через `/`, чтобы получить строку вида 
            `/users/admin`.
        f) Добавляем запись в словарь: `classes[prefix] = router_class`.
        6. Рекурсивно вызываем `create_router_classes` для всех 
        подпапок текущей папки:
        - Это позволяет находить роутеры глубоко в структуре папок.
        - Результат рекурсии объединяем с текущим словарем через 
        `classes.update()`.
        7. Возвращаем итоговый словарь префиксов -> классы роутеров.

        Args:
            base_path (Path, optional): директория, с которой начинается
            поиск роутеров.
            prefix_parts (List[str], optional): сегменты префикса URL 
            для вложенных роутеров.

        Returns:
            Dict[str, Type]: словарь вида {
                '/users': UsersRouter, 
                '/users/admin': AdminRouter,
            }.
        '''
        
        # Если не передан путь, используем стандартное расположение 
        # роутеров
        if base_path is None:
            # Так как мета находится в app/core/engine, нам нужно 
            # подняться обратно в app/
            top_level_dir = Path(__file__).parent.parent.parent
            # Прописываем директорию где находятся роутеры
            base_path = top_level_dir / 'api' / 'routers'
            
        # Список сегментов пути для формирования URL-префикса
        if prefix_parts is None:
            prefix_parts = []

        # Словарь, куда будут складываться найденные роутеры
        classes = {}

        # Проходим по всем элементам текущей папки (app/api/routers)
        for entry in base_path.iterdir():
            # Пропускаем папку с родительским классом роутеров 
            # (BaseRouter)
            if not entry.is_dir() or entry.name == 'base':
                continue
            # Каждый роутер в папке должен иметь название router.py
            router_file = entry / 'router.py'
            if router_file.exists():
                # Формируем путь модуля для importlib
                # Например: api.routers.users.router
                module_path = '.'.join(
                    ['api', 'routers'] + prefix_parts + [entry.name, 'router']
                )
                # Импортируем модуль по собранному пути
                module = importlib.import_module(module_path)

                # Ищем класс роутера внутри модуля
                router_class = None
                # Проходимся по всем аттрибутам в директории
                for attr_name in dir(module):
                    # Получаем аттрибут
                    attr = getattr(module, attr_name)
                    # Проверяем, что:
                    # 1) это класс
                    # 2) он наследует BaseRouter
                    # 3) это не сам BaseRouter
                    if (
                        isinstance(attr, type)
                        and issubclass(attr, BaseRouter)
                        and attr is not BaseRouter
                    ):
                        # Перезаписываем router_class
                        router_class = attr
                        break
                # Если есть файл но нет роутера - прокидываем ошибку
                if router_class is None:
                    raise RuntimeError(
                        f'Моудль {module_path} не имеет роутера'
                    )
                # Собираем url-путь роутера
                prefix = '/' + '/'.join(prefix_parts + [entry.name])
                # Присваиваем url-путь классу
                classes[prefix] = router_class

            # Если домен имеет какие-либо поддомены, они должны быть в
            # виде поддиректорий, так же с файлом router.py и другими 
            # поддиректориями, если требуется
            # Данной функцией с помощью рекурсии мы идем в глубь 
            # директории, пока не дойдем до конца
            deeper_classes = cls._create_router_classes(
                entry, 
                prefix_parts + [entry.name],
            )
            # Объединяем найденные роутеры с текущим словарем
            classes.update(deeper_classes)

        return classes
    
    @classmethod
    def _route_sort_key(
        cls, 
        router: BaseRoute,
    ) -> Tuple[int, int, int, str]:
        
        '''
        Вычисляет ключ для сортировки маршрутов FastAPI.

        Суть: маршруты с меньшим числом динамических сегментов (`{id}`) ```
        должны идти раньше, чтобы статические маршруты обрабатывались 
        в первую очередь. Это предотвращает ситуации, когда FastAPI 
        путает домен с идентификатором родительского домена частью 
        которого является текущий

        Args:
            router (BaseRoute): маршрут FastAPI для сортировки.

        Returns:
            Tuple[int, int, int, str]: кортеж, по которому можно 
            сортировать маршруты.
                Формат кортежа:
                    - dyn: число динамических сегментов 
                    (чем меньше, тем выше приоритет)
                    - -static: отрицательное число статических сегментов
                    (чем больше, тем выше приоритет)
                    - -total: отрицательное общее число сегментов 
                    (чем больше, тем выше приоритет)
                    - path: сам путь маршрута, для стабильности 
                    сортировки
        '''
        
        # Получаем строку пути маршрута
        path = (
            getattr(router, 'path', None) or 
            getattr(router, 'path_format', '') or ''
        )

        # Разделяем путь на сегменты, убираем пустые
        parts = [p for p in path.strip('/').split('/') if p]

        # Считаем динамические сегменты {param}
        dyn = sum(1 for p in parts if p.startswith('{'))

        # Считаем статические сегменты
        static = len(parts) - dyn

        # Общее количество сегментов
        total = len(parts)

        # Возвращаем ключ для сортировки
        return (dyn, -static, -total, path)

    @classmethod
    def _reorder_routes_on_startup(
        cls, 
        app: FastAPI,
    ) -> None:
        
        '''
        Пересортировывает маршруты приложения FastAPI после их 
        регистрации.

        FastAPI по умолчанию добавляет маршруты в порядке регистрации,
        что может вызвать проблемы, если есть пересечение статических и
        динамических путей.

        Args:
            app (FastAPI): экземпляр FastAPI, маршруты которого 
            нужно отсортировать.

        Side effects:
            Сортирует `app.router.routes` на месте.
        '''
        
        app.router.routes.sort(key=cls._route_sort_key)
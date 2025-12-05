class BaseRouter:
    
    '''
    Базовый класс FastApi роутера, от которого необходимо наследоваться, 
    чтобы получить ожидаемый функционал в других роутерах.
    '''

    NO_ROUTER: str = (
        "Для любого роутера обязательно должно быть поле `self.router`, "
        "которое используется для регистрации маршрутов."
    )

    NO_ROUTER_KEYS: str = (
        "Информация о роутере должна содержать все необходимые ключи: "
        "`path`, `methods` и `status_code`."
    )

    def register_routes (
        self,
    ) -> None:
        '''
        Зарегистрировать все существующие роутеры в объекте класса-
        роутера FastApi.
        '''
        for attribute_name in dir(self):
            attr = getattr(self, attribute_name)
            if callable(attr) and hasattr(attr, '_route_info'):
                info = attr._route_info
                try:
                    if info.get('is_websocket'):
                        self.router.add_websocket_route(
                            info['path'],
                            attr,
                            name=info.get('description') 
                        )
                    else:
                        self.router.add_api_route(
                            info['path'],
                            attr,
                            methods=info['methods'],
                            status_code=info['status_code'],
                        )
                except AttributeError:
                    raise AttributeError(self.NO_ROUTER)
                except KeyError:
                    raise KeyError(self.NO_ROUTER_KEYS)
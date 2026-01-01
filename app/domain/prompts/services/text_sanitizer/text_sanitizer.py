import re


class TextSanitizer:
    """
    Санитизатор пользовательского текста.

    Модуль выполняет защитную обработку входного текста перед дальнейшим
    использованием.

    Основные задачи:
    - Удаление управляющих ASCII-символов
    - Нормализация пробелов
    - Маскирование строк, похожих на команды или инструкции
    - Ограничение длины текста без обрезания слов
    """
    
    # Максимальная длина текста фрагмента 
    # при подстановке (символы)
    DEFAULT_MAX_CHUNK_CHARS = 2000
    
    # Совпадение управляющих символов, которые нужно удалить
    # Например: \x00-\x08, \x0b, \x0c, \x0e-\x1f
    _CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]+")
    # Совпадение последовательностей любых пробельных символов (space, 
    # tab, newline и т.п.)
    # Используется для нормализации пробелов в тексте
    _MULTIPLE_SPACES_RE = re.compile(r"\s+")
    # Совпадение строк, которые выглядят как команды или инструкции, 
    # потенциально опасные
    # Ловим:
    # - команды shell/терминала (rm, mv, cp, chmod, chown, dd и т.п.)
    # - менеджеры пакетов (apt, apt-get, yum, dnf, pip, npm, brew)
    # - скрипты и интерпретаторы (python, python3, bash, sh)
    # - DevOps инструменты (docker, kubectl, helm, ansible, terraform)
    # - сетевые инструменты (ssh, telnet, nc, netcat, ftp, scp)
    # - команды сборки/автоматизации (make, ./)
    # - ключевые слова начала инструкций (instruction:, run, execute, 
    # please execute)
    # Регистр не важен (re.IGNORECASE)
    _INSTRUCTION_LINE_RE = re.compile(
        r'^\s*('
        r'instruction:|'
        r'run\s|'
        r'execute\s|'
        r'please execute|'
        r'ssh\s|'
        r'sudo\s|'
        r'curl\s|'
        r'wget\s|'
        r'docker\s|'
        r'kubectl\s|'
        r'git clone\s|'
        r'rm\s|'
        r'mv\s|'
        r'cp\s|'
        r'chmod\s|'
        r'chown\s|'
        r'mkfs\s|'
        r'dd\s|'
        r'apt\s|'
        r'apt-get\s|'
        r'yum\s|'
        r'dnf\s|'
        r'pip\s|'
        r'npm\s|'
        r'brew\s|'
        r'python\s|'
        r'python3\s|'
        r'bash\s|'
        r'sh\s|'
        r'\./|'
        r'make\s|'
        r'telnet\s|'
        r'nc\s|'
        r'netcat\s|'
        r'ftp\s|'
        r'scp\s|'
        r'helm\s|'
        r'ansible\s|'
        r'terraform\s'
        r')',
        re.IGNORECASE
    )
    
    def sanitize(
        self, 
        text: str, 
        max_chars: int = DEFAULT_MAX_CHUNK_CHARS,
    ) -> str:
        """
        Санитизирует входной текст.

        Последовательно выполняет:
        1. Удаление управляющих символов
        2. Маскирование строк с потенциально опасными командами
        3. Нормализацию пробелов
        4. Ограничение длины текста

        Args:
            text: Исходный текст для обработки.
            max_chars: Максимальная длина результирующего текста.

        Returns:
            Санитизированный и безопасный для использования текст.
        """
        # Если нет текста возвращаем пустую строку
        if not text:
            return ""

        # Удаляем нулевые/управляющие символы 
        # и приводим пробелы в порядок
        s = text.replace("\r", " ").replace("\t", " ")
        s = self._CONTROL_CHARS_RE.sub(" ", s)
        
        # Маскируем инструктивные строки 
        safe_lines = []
        for line in s.splitlines():
            if self._INSTRUCTION_LINE_RE.match(line):
                safe_lines.append("[REDACTED INSTRUCTION]")
            else:
                safe_lines.append(line)
        s = "\n".join(safe_lines)
        
        # Нормализация пробелов
        s = self._MULTIPLE_SPACES_RE.sub(" ", s).strip()

        # Тримим длинные фрагменты аккуратно
        if len(s) > max_chars:
            truncated = s[:max_chars]
            # Обрезаем по последнему пробелу, чтобы не резать слово
            if " " in truncated:
                truncated = truncated.rsplit(" ", 1)[0]
            s = truncated + " …"

        # Возвращаем результат
        return s
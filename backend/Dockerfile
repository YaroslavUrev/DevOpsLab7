FROM python:3.12
# Рабочая директория
WORKDIR /app
# Установка PDM
RUN pip install --no-cache-dir pdm
# Копируем файлы PDM
COPY pyproject.toml pdm.lock README.md ./
# Копируем исходный код приложения
COPY src ./src
# Устанавливаем зависимости
RUN pdm install --prod --no-self
ENV PYTHONPATH=/app/src
# Запуск приложения
ENTRYPOINT ["pdm", "run", "python", "-m", "user_backend"]


# Размещение на хостинге

Приложение принимает HTTP-запросы на порту 7860. Сборка использует CPU-версии PyTorch и загружает веса EasyOCR для обоих языковых режимов.

## Бесплатная демонстрация в GitHub Codespaces

1. Открыть вкладку **Codespaces** в меню **Code** репозитория и создать среду на двухъядерной машине либо запустить существующую.
2. Дождаться установки зависимостей. При первом запуске VS Code может запросить доверие к папке проекта. Если автоматический запуск прервался, выполните в терминале `bash .devcontainer/setup.sh && bash .devcontainer/start.sh`.
3. На вкладке **Ports** у порта 7860 выбрать **Port Visibility → Public**. Скопировать адрес с окончанием .app.github.dev.
4. Проверить ссылку в браузере без авторизации. Маршрут /health возвращает статус ok. Для проверки OCR загрузите изображение документа в JPG или PNG.

Публичный адрес веб-приложения доступен, пока Codespace запущен. Перед защитой возобновите среду, откройте ссылку и проверьте распознавание. Личный аккаунт GitHub включает бесплатную месячную квоту Codespaces.

[Квота](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces#free-quota) · [Публичный порт](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace#sharing-a-port)

## Запуск в контейнере

Для площадки с поддержкой Docker используйте Dockerfile в корне. Например, для Hugging Face Docker Space в начало README Space добавьте метаданные. Создание Docker Space требует подходящего тарифа.

```yaml
---
title: Распознавание документов
sdk: docker
app_port: 7860
---
```

Проверить сборку и запуск можно командами ниже.

```sh
docker build -t ocr-documents .
docker run --rm -p 7860:7860 ocr-documents
```

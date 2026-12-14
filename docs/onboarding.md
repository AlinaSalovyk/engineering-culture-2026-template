# Onboarding

## Звіт, який написала я

Проєкт: https://github.com/Hyptofon/engineering-culture
Звіт: https://github.com/Hyptofon/engineering-culture/issues/58
Час проходу: 7 хвилин.

## Зауваження про мій README

Звіт: https://github.com/AlinaSalovyk/engineering-culture-2026-template/issues/36

1. У розділі «Вимоги» було вказано `Python 3.12 або новіший`, тоді як `Makefile` на Windows жорстко викликає `py -3.12`. Уточнила в `README.md` вимогу `Python 3.12` та додала підказку про ручне створення `venv` через `py -3 -m venv venv` для інших версій 3.12+.
2. У підрозділі «Запуск з релізу» залишалася застаріла команда для `v0.1.0` без `APP_ENV`, що не збігалася з локальним прикладом `0.1.1`. Оновила команду на `ghcr.io/alinasalovyk/engineering-culture-2026-template:v0.1.1` із `-e APP_ENV=local` та очікуваною відповіддю `{"status":"ok","version":"0.1.1"}` (із посиланням на `docs/rollback.md` для `v0.1.0`).
3. У розділі «Запуск» бракувало підказки для Windows PowerShell щодо аліаса `curl`. Додала примітку використовувати `curl.exe http://127.0.0.1:8000/health` або `Invoke-RestMethod http://127.0.0.1:8000/health`.
4. У розділі «Документація» посилання вело лише на `ADR-0003`. Додала також посилання на `docs/adr/0001-code-style.md`, `docs/adr/0002-pricing-refactoring.md` і цей документ `docs/onboarding.md`.

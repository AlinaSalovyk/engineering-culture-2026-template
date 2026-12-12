# Пайплайн

## Дефект 1. Пайплайн не запускався на pull request

**Що було не так.** У секції `on:` файлу `.github/workflows/ci.yml` було вказано лише тригер `push` у `main`, а тригера `pull_request:` не було. Через це гілка pull request не перевірялася основним пайплайном до злиття, а в налаштуваннях Rulesets не з’являлися перевірки `lint` і `test` для вибору в required status checks.

**Як побачили.** Після відкриття PR `#20` (`feat/tests-and-ci`) у переліку перевірок запустилися лише `Мутанти курсу` та `Перевірка курсу`, тоді як жоден job із `CI` (`lint`, `test`, `build`) не стартував.

**Як полагодили.** Додали `pull_request:` у блок `on:` у `.github/workflows/ci.yml` (коміт `bb354a8`).

## Дефект 2. Job `lint` падав до старту перевірки

**Що було не так.** У job `lint` був відсутній початковий крок отримання коду репозиторію (`actions/checkout@v7`), через що `actions/setup-python@v7` із `cache: pip` і подальший `make lint` запускалися в порожньому робочому каталозі.

**Як побачили.** У прогоні `CI` №22 на PR `#20` (ID `48989438902`) job `lint` миттєво завершився з помилкою на кроці `Поставити Python`: `No file in .../engineering-culture-2026-template matched to [**/requirements.txt or **/pyproject.toml] for pip. Make sure you have checked out the target repository...`.

**Як полагодили.** Додали крок `- name: Забрати код` із `uses: actions/checkout@v7` на початок `jobs.lint.steps` у `.github/workflows/ci.yml` (коміт `954e749`).

## Дефект 3. Job `test` приховував падіння тестів

**Що було не так.** На кроці `Тести` (`run: make test`) у job `test` було ввімкнено `continue-on-error: true`. Через це провалений тест не переводив job `test` у статус `failure`, і перевірка лишалася зеленою навіть за зламаного коду.

**Як побачили.** Переглянули секцію `jobs.test.steps` у `.github/workflows/ci.yml` після виправлення запуску пайплайна на PR: `continue-on-error: true` поглинає помилку `pytest`, залишаючи крок умовно успішним.

**Як полагодили.** Видалили рядок `continue-on-error: true` із кроку `Тести` в `.github/workflows/ci.yml` (коміт `954e749`).

# python-nosigill

Пересобранные Python-колёса для x86-64 **без SSE4.2**: пакет собирается с
`-Dcpu-baseline=NONE` — весь SIMD уходит в runtime-диспетчер и включается
только на CPU, который его поддерживает. Базовый уровень инструкций —
обычный x86-64 (SSE2), как у всего проекта [NoSIGILL](https://github.com/NoSIGILL).

Собирается GitHub Actions (`.github/workflows/wheels.yml`), готовые колёса —
в [релизах этого репозитория](https://github.com/NoSIGILL/python-nosigill/releases)
(rolling-релиз, ассеты перезаливаются с `--clobber`).

## Таблица пакетов

| Пакет | Версия | Python | linux x86_64 | windows x64 | Примечание |
|---|---|---|---|---|---|
| numpy | 2.0.2 | 3.9 | ✅ | ✅ | последний numpy для 3.9 (2.1+ требует ≥3.10) |
| numpy | 2.2.6 | 3.10 | ✅ | ✅ | последний numpy для 3.10 (2.3+ требует ≥3.11) |
| numpy | 2.4.6 | 3.11 | ✅ | ✅ | последний numpy для 3.11 (2.5+ требует ≥3.12) |
| numpy | 2.5.5 | 3.12 | ✅ | ✅ | |
| numpy | 2.6.0 | 3.12 | ✅ | ✅ | актуальная |
| scipy | — | — | план | план | та же схема (OpenBLAS DYNAMIC_ARCH уже умеет CORE2) |
| pandas | — | — | план | план | по запросу |

Планируемые имена файлов в релизе: `numpy-<версия>-cp<NN>-cp<NN>-<платформа>.whl`
+ `SHA256SUMS.txt` рядом.

## Как поставить

```bash
# выбрать ассет под свою версию python и платформу из релиза, затем
pip install "https://github.com/NoSIGILL/python-nosigill/releases/download/python-wheels-1/numpy-2.5.5-cp312-cp312-manylinux_2_35_x86_64.whl"
# или локальный файл:
pip install numpy-2.5.5-cp312-cp312-win_amd64.whl
```

Проверка: `python -c "from numpy._core._multiarray_umath import __cpu_baseline__; print(__cpu_baseline__)"`
— должно печатать `[]` (никакой обязательный SIMD-уровень не требуется).

## Почему это нужно

numpy **2.4.0 (декабрь 2025)** поднял обязательный baseline до **x86-64-v2
(SSE4.2)** — официальные колёса падают с SIGILL/ImportError на Core 2 /
K10 / Phenom II и прочих CPU до Nehalem. Полный разбор — в
NUMPY-SSE41-отчёт.md проекта NoSIGILL (сессия 13). Короткий ответ:

- пересобрать можно и несложно (сложность 2/10), но флаг
  `-Dcpu-baseline="SSE41"` в 2.4+ **не работает**: legacy-имена
  перенаправляются (X86_REDIRECT) в X86_V2;
- рабочий рецепт — `-Dcpu-baseline=NONE` (весь SIMD через runtime-dispatch).

## Рецепт сборки (воспроизвести у себя)

```bash
pip download numpy==2.5.5 --no-binary :all: --no-deps -d src
pip wheel src/numpy-*.tar.gz \
  -Csetup-args=-Dcpu-baseline=NONE \
  -Csetup-args=-Dcpu-dispatch="max -xop -fma4" \
  -w dist --no-deps
```

Каждое колёсно-сборочное задание CI дополнительно:

1. проверяет рантайм-отчёт numpy: `__cpu_baseline__ == []`;
2. на linux гоняет импорт и операции (`sum`/`matmul`/`linspace`) под
   **qemu `-cpu Penryn`** (SSE4.1, без SSE4.2) — trixie qemu-user 10.0.13,
   как в остальном проекте.

## Ограничения и заметки

- linux-колёса собираются на ubuntu-22.04 → платформенный тег не
  manylinux (нужен хост с glibc ≥ 2.35; Windows-колёса обычные win_amd64).
- bundled OpenBLAS (scipy-openblas64) использует DYNAMIC_ARCH — ядра
  выбираются по CPUID в рантайме, минимум у сборок scipy-wheels —
  Prescott/CORE2; на Penryn проверено в NUMPY-SSE41-отчёт.md.
- numpy 2.0.2/2.2.6 (для 3.9/3.10) собираются тем же флагом: до 2.4
  редиректа имён ещё нет, `NONE` работает во всей линейке 2.x.
- Если какая-то операция неожиданно требует нового SIMD — см. отчёт:
  на Penryn всё ок; падение на SSE2-only CPU (K8 до 2005) возможно только
  в недостижимых путях, аналогично остальному проекту.

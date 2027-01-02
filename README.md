<div align="center">

<img src=".github/assets/python-nosigill.png" alt="python-nosigill" width="140"/>

# python-nosigill

**numpy для CPU без SSE4.2: официальный baseline x86-64-v2 с numpy 2.4 обойдён.**

[![wheels](https://github.com/NoSIGILL/python-nosigill/actions/workflows/wheels.yml/badge.svg)](https://github.com/NoSIGILL/python-nosigill/actions/workflows/wheels.yml)
[![Latest release](https://img.shields.io/github/v/release/NoSIGILL/python-nosigill)](https://github.com/NoSIGILL/python-nosigill/releases/latest)
![ISA floor](https://img.shields.io/badge/ISA_floor-SSE2-success)
[![License](https://img.shields.io/github/license/NoSIGILL/python-nosigill)](LICENSE)

Неофициальные колёса [numpy/numpy](https://github.com/numpy/numpy) для CPU без SSE4.2/AVX. Вопросы по сборке — в Issues этого репозитория.

</div>

> [!NOTE]
> **Часть проекта [NoSIGILL](https://github.com/NoSIGILL)** — борьбы с искусственным устареванием процессоров и других комплектующих ПК.
>
> Софт, который по сути мог бы работать на старых машинах, искусственно поднимается в требованиях или пересобирается с флагами оптимизации без расчёта на пользователей слабых и старых устройств — и работоспособное железо объявляется «устаревшим».
>
> Напоминание разработчикам: миллионы людей продолжают работать на компьютерах 2012, 2010, 2008 и даже 2006 годов и не имеют средств на обновление. Замена процессора, как правило, тянет за собой материнскую плату и память — это сотни тысяч рублей или тысячи долларов.
>
> Мы пересобираем популярный софт с честной архитектурной базой x86-64 и проверяем каждый бинарь, чтобы он запускался и на таких машинах.

## Быстрый старт

Выберите колесо под свою версию Python и платформу в [релизе](https://github.com/NoSIGILL/python-nosigill/releases/latest) и поставьте через pip:

```bash
pip install https://github.com/NoSIGILL/python-nosigill/releases/download/python-wheels-1/numpy-2.5.5-cp312-cp312-linux_x86_64.whl
# или локальный файл:
pip install numpy-2.5.5-cp312-cp312-win_amd64.whl
```

Проверка: `python -c "from numpy._core._multiarray_umath import __cpu_baseline__; print(__cpu_baseline__)"` — должно печатать `[]`.

## Требования

- **CPU** — любой x86-64 (SSE2): Pentium D, Core 2, K8/K10, Phenom и новее.
- **Python** — 3.9–3.12.
- **ОС** — Linux x64 с glibc ≥ 2.35 или Windows x64.

## Пакеты

| Пакет | Версия | Python | Linux | Windows | Примечание |
| --- | --- | --- | --- | --- | --- |
| numpy | 2.0.2 | 3.9 | ✅ | ✅ | последний numpy для 3.9 (2.1+ требует ≥ 3.10) |
| numpy | 2.2.6 | 3.10 | ✅ | ✅ | последний numpy для 3.10 (2.3+ требует ≥ 3.11) |
| numpy | 2.4.6 | 3.11 | ✅ | ✅ | последний numpy для 3.11 (2.5+ требует ≥ 3.12) |
| numpy | 2.5.5 | 3.12 | ✅ | ✅ | |
| numpy | 2.6.0 | 3.12 | ✅ | ✅ | актуальная |
| scipy | — | — | план | план | та же схема: OpenBLAS DYNAMIC_ARCH умеет CORE2 |
| pandas | — | — | план | план | по запросу |

## ISA floor

numpy **2.4.0** поднял обязательный baseline до **x86-64-v2 (SSE4.2)** — официальные колёса падают с SIGILL/ImportError на CPU до Nehalem. Флаг `-Dcpu-baseline="SSE41"` в 2.4+ не работает: legacy-имена редиректятся (X86_REDIRECT) в X86_V2. Рабочий рецепт — `-Dcpu-baseline=NONE`: базовый уровень инструкций — исходный x86-64 (SSE2), весь SIMD уходит в runtime-диспетчер и включается только на CPU, который его поддерживает.

## Проверка выпуска

- В каждом задании CI проверяется рантайм-отчёт numpy: `__cpu_baseline__ == []`.
- На Linux импорт и операции (`sum`/`matmul`/`linspace`) гоняются под qemu `-cpu Penryn` (SSE4.1, без SSE4.2).

## Работа на целевом железе

![numpy 2.2.6 на Core 2 Duo E8400](.github/assets/numpy_working_proof_screenshot.jpg)
*Установка numpy 2.2.6 (cp310, win_amd64) и `__cpu_features__`: Active — MMX…SSE4.1, Disabled — POPCNT, SSE42, AVX; справа CPU-Z: Core 2 Duo E8400.*

<details>
<summary><b>Не входит · Сборка · Структура репозитория</b></summary>

### Не входит

- macOS, 32-бит, ARM; scipy и pandas — в плане.

### Сборка

GitHub Actions (`.github/workflows/wheels.yml`); релиз `python-wheels-1` — rolling: новые версии numpy/Python добавляются в него же (ассеты перезаливаются с `--clobber`). Рецепт для локальной сборки:

```bash
pip download numpy==2.5.5 --no-binary :all: --no-deps -d src
pip wheel src/numpy-*.tar.gz \
  -Csetup-args=-Dcpu-baseline=NONE \
  -Csetup-args=-Dcpu-dispatch="max -xop -fma4" \
  -w dist --no-deps
```

### Заметки

- Linux-колёса собираются на ubuntu-22.04 → платформенный тег `linux_x86_64`, нужен хост с glibc ≥ 2.35.
- bundled OpenBLAS (scipy-openblas64) — DYNAMIC_ARCH: ядра выбираются по CPUID, минимум у сборок scipy-wheels — Prescott/CORE2; на Penryn проверено.
- numpy 2.0.2/2.2.6 (для 3.9/3.10) собираются тем же флагом: до 2.4 редиректа имён ещё нет, `NONE` работает во всей линейке 2.x.

### Структура

```
tools/                     — скрипты проверки колёс
.github/workflows/wheels.yml — сборка матрицы numpy × Python × ОС
```

</details>

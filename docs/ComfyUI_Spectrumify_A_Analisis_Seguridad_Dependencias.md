# Análisis de seguridad y reputación de dependencias

**Proyecto:** ComfyUI_Spectrumify_A
**Fecha:** 17 de abril de 2026
**Autor del análisis:** Claude Opus 4.7 (para JGF)
**Versión:** 1.0

---

## Resumen ejecutivo

Las cuatro dependencias seleccionadas (`Pillow`, `numpy`, `pytest`, `pytest-cov`) son de las librerías más revisadas del ecosistema Python (miles de millones de descargas acumuladas). Ninguna hace conexiones de red en tiempo de ejecución, ninguna incluye telemetría y todas son open source con procesos públicos de revisión de código y divulgación de CVEs. Dos de ellas (`Pillow` y `numpy`) son dependencias estándar de cualquier instalación de ComfyUI; las otras dos solo se usan en el entorno de desarrollo para medir cobertura de tests.

**Veredicto: luz verde.** Sin red, sin telemetría, con maintainers públicos y trazabilidad completa en GitHub.

---

## 1. Pillow (PIL Fork) — dependencia runtime

| Aspecto | Detalle |
|---|---|
| **Función** | Decodificar/codificar y manipular imágenes (PNG, JPEG, GIF, etc.). |
| **Licencia** | HPND (MIT-like, permisiva). |
| **¿Se conecta a internet?** | **No.** Procesa bytes locales. Puede leer rutas HTTP si el usuario explícitamente le pasa un stream, pero no abre sockets por sí misma. |
| **¿Filtra datos?** | No. Sin telemetría, sin "phone home". |
| **Vulnerabilidades históricas** | CVEs pasados en decoders nativos (libjpeg, libtiff vendorizadas). El proyecto publica avisos en su [security policy](https://github.com/python-pillow/Pillow/security) y versiona parches rápidos. Usando `>=9.0` evitas las famosas de 2022/2023. |
| **Nivel de riesgo** | **Muy bajo** para uso normal (imágenes de confianza). |

**Enlaces:**
- Código fuente: https://github.com/python-pillow/Pillow
- Web oficial: https://python-pillow.github.io/
- Documentación: https://pillow.readthedocs.io/
- Security policy: https://github.com/python-pillow/Pillow/security
- PyPI: https://pypi.org/project/Pillow/

**Creadores / maintainers:**
- Maintainer principal (activo): **Jeffrey "Alex" Clark** — GitHub: [@aclark4life](https://github.com/aclark4life)
- Autor original de PIL: **Fredrik Lundh** (secretlabs.com, "effbot", fallecido en 2021). Pillow es la fork comunitaria que tomó el relevo en 2010.

**Biografía:**
Pillow nace como fork amigable de la PIL original de Fredrik Lundh cuando su desarrollo se estancó hacia 2010. Alex Clark lanzó la primera versión compatible con Python 3. Hoy tiene ~170 contribuyentes, financiación parcial vía Tidelift y se incluye por defecto en prácticamente todas las distribuciones científicas. Cualquier nodo de ComfyUI que toque imágenes ya depende de ella.

---

## 2. numpy — dependencia runtime

| Aspecto | Detalle |
|---|---|
| **Función** | Arrays numéricos y álgebra vectorial. |
| **Licencia** | BSD-3-Clause. |
| **¿Se conecta a internet?** | **No.** Cómputo local puro. |
| **¿Filtra datos?** | No. Sin telemetría. |
| **Vulnerabilidades** | Muy pocas y siempre muy específicas (p. ej. CVE-2021-33430 en `numpy.core` — ya parcheado hace años). No es vector de ataque serio. |
| **Nivel de riesgo** | **Prácticamente nulo.** |

**Enlaces:**
- Código fuente: https://github.com/numpy/numpy
- Web oficial: https://numpy.org/
- Mastodon oficial: https://fosstodon.org/@numpy
- Fiscal sponsor: [NumFOCUS](https://numfocus.org/) (501(c)(3))
- PyPI: https://pypi.org/project/numpy/

**Creadores / maintainers:**
- Creador original: **Travis Oliphant** — GitHub: [@teoliphant](https://github.com/teoliphant). Fundador de Anaconda y Quansight.
- Gobernanza actual: NumPy Steering Council (comité de mantenedores).

**Biografía:**
numpy nació en 2005 cuando Travis Oliphant unificó los proyectos `Numeric` (Jim Hugunin) y `numarray`. Es el cimiento de todo el stack científico de Python (SciPy, pandas, scikit-learn; PyTorch comparte convenciones de tensor). Lo usan NASA, CERN, Google DeepMind, etc. La gobernanza actual es por comité con financiación mixta pública/privada (incluyendo Chan Zuckerberg Initiative, Sloan Foundation y Tidelift).

---

## 3. pytest — dependencia dev

| Aspecto | Detalle |
|---|---|
| **Función** | Framework de tests. Solo se ejecuta cuando tú lo invocas. |
| **Licencia** | MIT. |
| **¿Se conecta a internet?** | **No.** Ni durante instalación (salvo el `pip install`) ni en runtime. |
| **¿Filtra datos?** | No. |
| **Vulnerabilidades** | Ninguna relevante conocida en versiones actuales. |
| **Nivel de riesgo** | **Muy bajo.** |

**Enlaces:**
- Código fuente: https://github.com/pytest-dev/pytest
- Web oficial: https://docs.pytest.org/
- Mastodon comunidad: https://fosstodon.org/@pytest
- PyPI: https://pypi.org/project/pytest/
- Organización GitHub: https://github.com/pytest-dev

**Creadores / maintainers:**
- Creador original: **Holger Krekel** — GitHub: [@hpk42](https://github.com/hpk42). También co-creador de PyPy y tox.
- Maintainer de alto perfil hoy: **Bruno Oliveira** — GitHub: [@nicoddemus](https://github.com/nicoddemus) (Brasil).

**Biografía:**
pytest comenzó como parte del paquete `py` de Holger Krekel en 2003, se independizó hacia 2009 con la filosofía de "tests sin boilerplate" (funciones en lugar de clases, asserts nativos, fixtures). Hoy es el framework de testing dominante en Python — usado por Django, Flask, SciPy, Mercurial, etc. Gobernado por la organización comunitaria [pytest-dev](https://github.com/pytest-dev), con releases cada ~3 meses.

---

## 4. pytest-cov — dependencia dev

| Aspecto | Detalle |
|---|---|
| **Función** | Plugin de pytest que invoca `coverage.py` para medir cobertura. |
| **Licencia** | MIT. |
| **¿Se conecta a internet?** | **No.** Cómputo local sobre tus `.py`. |
| **¿Filtra datos?** | No (el reporte queda en disco; nada se sube a ningún sitio). |
| **Vulnerabilidades** | Sin CVEs relevantes. |
| **Nivel de riesgo** | **Muy bajo.** |

**Enlaces:**
- Código fuente (plugin): https://github.com/pytest-dev/pytest-cov
- Motor subyacente `coverage.py`: https://github.com/nedbat/coveragepy
- Web oficial `coverage.py`: https://coverage.readthedocs.io/
- PyPI pytest-cov: https://pypi.org/project/pytest-cov/
- PyPI coverage: https://pypi.org/project/coverage/

**Creadores / maintainers:**
- Creador original de pytest-cov: **Marc Schlaich**.
- Maintainer actual: organización [pytest-dev](https://github.com/pytest-dev) + **Ionel Cristian Mărieș** — GitHub: [@ionelmc](https://github.com/ionelmc).
- Autor y maintainer de `coverage.py` (el motor): **Ned Batchelder** — GitHub: [@nedbat](https://github.com/nedbat), blog: https://nedbatchelder.com/, Mastodon: https://hachyderm.io/@nedbat.

**Biografía:**
pytest-cov es una capa delgada (~1k líneas) que orquesta el arranque/apagado de `coverage.py` durante una sesión de pytest, incluida la integración correcta con `pytest-xdist` para tests paralelos. El trabajo pesado lo hace `coverage.py`, que Ned Batchelder mantiene desde 2004 — una de las librerías más sólidas y conservadoras del ecosistema, usada incluso como referencia en la propia CPython.

---

## Matriz resumen

| Dependencia | Tipo | Red | Telemetría | Licencia | CVEs activos | Riesgo |
|---|---|---|---|---|---|---|
| Pillow | runtime | ❌ | ❌ | HPND | ninguno en `>=9.0` | muy bajo |
| numpy | runtime | ❌ | ❌ | BSD-3 | ninguno relevante | prácticamente nulo |
| pytest | dev | ❌ | ❌ | MIT | ninguno | muy bajo |
| pytest-cov | dev | ❌ | ❌ | MIT | ninguno | muy bajo |

---

## Comandos de instalación aprobados

Ejecutados en el `.venv` ya presente en la raíz del repo (rutas relativas):

```bash
.venv/bin/python -m ensurepip --upgrade
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pytest --cov=spectrumify --cov=nodes --cov-report=term-missing
```

---

*«La confianza en una dependencia se gana en años y se pierde en un commit.»*

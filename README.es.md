# AI Multilingual Travel Assistant

Explora un asistente de viajes simulado en inglés, español y portugués, con presupuesto ilustrativo e historial de sesión. Los adaptadores opcionales OpenAI, Gemini y Claude transmiten respuestas con una clave del visitante.

**Prototipo educativo. No desplegado.**

![Captura real local con datos sintéticos](assets/demo.png)

## Arquitectura y aprendizaje

Streamlit proporciona la interfaz y el estado de sesión; `src/` contiene validación y lógica; `tests/` reúne pruebas unitarias y AppTest. Consulta la [guía educativa](docs/LEARNING.md) para conocer el flujo, limitaciones y un ejercicio.

## Instalación local

Utiliza Python 3.12 en un entorno virtual nuevo. Instala con `python -m pip install -r requirements-dev.txt` y ejecuta `python -m streamlit run app.py` desde esta carpeta. Ejecuta `python -m pytest -q tests` para probar. Las versiones directas están fijadas; la instantánea transitiva para Windows/Python 3.12 no tiene hashes y se verificó una instalación limpia en Linux. No es un archivo de bloqueo multiplataforma.

## Ejemplo

Elige el idioma de la interfaz → selecciona Demo — simulada → solicita un itinerario ficticio de tres días → abre el presupuesto ilustrativo. Las respuestas de demostración siguen el idioma seleccionado.

## Privacidad y limitaciones

La demostración no llama a ningún servicio de IA. Al seleccionar un proveedor se le envía la conversación y se aplican sus políticas. No introduzcas información privada. Los costos son estimaciones con tarifas ingresadas por el usuario. No se han verificado llamadas reales.

## Validación y procedencia

Resultados locales en Windows/Python 3.12 del 8 de diciembre de 2026: 15 pruebas aprobadas; núcleo 90 % y aplicación completa 85 %. La cobertura completa incluye `app.py` y `src`. Una instalación limpia en Linux/Python 3.12 también aprobó 15 pruebas con 85 % de cobertura de aplicación y núcleo; no se ejecutó GitHub Actions. El código nuevo y los ejemplos sintéticos se desarrollaron para este portafolio en diciembre de 2026. El propietario confirmó los derechos del código original y de las capturas sintéticas; las dependencias conservan sus propias licencias.

## Próximos pasos

Mejorar la accesibilidad y las traducciones.

Omar Morales — Paraguay.

Third-party dependency inventory / Inventario de dependencias: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
